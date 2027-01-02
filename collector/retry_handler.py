import time
import logging

import requests

from config import Config
from collector.quota_manager import (
    reserve_request,
    activate_cooldown
)

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


logger = logging.getLogger(__name__)


def get_cooldown_seconds(response):

    retry_after = response.headers.get(
        "Retry-After"
    )

    if retry_after:

        try:

            return max(1, int(retry_after))

        except (ValueError, TypeError):

            try:

                retry_time = parsedate_to_datetime(
                    retry_after
                )

                if retry_time.tzinfo is None:
                    retry_time = retry_time.replace(
                        tzinfo=timezone.utc
                    )

                remaining = (
                    retry_time
                    - datetime.now(timezone.utc)
                ).total_seconds()

                return max(1, int(remaining) + 1)

            except (ValueError, TypeError, OverflowError):
                pass

    return 900

def is_retryable(error):

    if isinstance(
        error,
        (
            requests.exceptions.Timeout,
            requests.exceptions.ConnectionError
        )
    ):
        return True

    if isinstance(error, requests.exceptions.HTTPError):

        if error.response is None:
            return False

        return error.response.status_code in {
            408, 500, 502, 503, 504
        }

    return False


def fetch_with_retry(
    fetch_function,
    *args,
    api_name=None,
    **kwargs
):

    max_retries = Config.MAX_RETRIES
    retry_delay = Config.RETRY_DELAY_SECONDS

    for attempt in range(max_retries + 1):

        try:

            # Reserve quota before every API attempt
            if api_name is not None:

                if not reserve_request(api_name):

                    logger.warning(
                        "API request blocked by quota: %s",
                        api_name
                    )

                    return None

            result = fetch_function(
                *args,
                **kwargs
            )

            return result

        except Exception as error:

            # HTTP 429 rate limit protection
            if (
                isinstance(
                    error,
                    requests.exceptions.HTTPError
                )
                and error.response is not None
                and error.response.status_code == 429
            ):

                if api_name is not None:

                    seconds = get_cooldown_seconds(
                        error.response
                    )

                    activate_cooldown(
                        api_name,
                        seconds
                    )

                    logger.warning(
                        "API cooldown activated: %s",
                        api_name
                    )

                return None

            if not is_retryable(error):

                logger.error(
                    "Non-retryable error: %s",
                    type(error).__name__
                )

                return None

            if attempt == max_retries:

                logger.error(
                    "Maximum API attempts reached."
                )

                return None

            delay = retry_delay * (2 ** attempt)

            logger.warning(
                "API attempt %s failed. "
                "Retrying in %s seconds.",
                attempt + 1,
                delay
            )

            time.sleep(delay)

    return None