import pytest
import requests

from unittest.mock import Mock

from config import Config
from collector import retry_handler


@pytest.fixture(autouse=True)
def retry_config(monkeypatch):

    monkeypatch.setattr(
        Config, "MAX_RETRIES", 2
    )

    monkeypatch.setattr(
        Config, "RETRY_DELAY_SECONDS", 5
    )

    monkeypatch.setattr(
        retry_handler.time, "sleep", Mock()
    )


def test_first_attempt_success():

    fetch = Mock(
        return_value={"success": True}
    )

    result = retry_handler.fetch_with_retry(fetch)

    assert result == {"success": True}
    assert fetch.call_count == 1


def test_retry_success():

    fetch = Mock(
        side_effect=[
            requests.exceptions.Timeout(),
            {"success": True}
        ]
    )

    result = retry_handler.fetch_with_retry(fetch)

    assert result == {"success": True}
    assert fetch.call_count == 2


def test_maximum_retries():

    fetch = Mock(
        side_effect=requests.exceptions.Timeout()
    )

    result = retry_handler.fetch_with_retry(fetch)

    assert result is None
    assert fetch.call_count == 3


def test_non_retryable_error():

    fetch = Mock(
        side_effect=ValueError("Invalid request")
    )

    result = retry_handler.fetch_with_retry(fetch)

    assert result is None
    assert fetch.call_count == 1


def test_exponential_backoff():

    fetch = Mock(
        side_effect=requests.exceptions.Timeout()
    )

    retry_handler.fetch_with_retry(fetch)

    delays = [
        call.args[0]
        for call in
        retry_handler.time.sleep.call_args_list
    ]

    assert delays == [5, 10]


def test_rate_limit_no_retry():

    response = requests.Response()
    response.status_code = 429

    fetch = Mock(
        side_effect=requests.exceptions.HTTPError(
            response=response
        )
    )

    result = retry_handler.fetch_with_retry(fetch)

    assert result is None
    assert fetch.call_count == 1