import pytest
import requests

from unittest.mock import Mock
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from email.utils import format_datetime

from config import Config

from collector.quota_manager import (
    reserve_request,
    get_usage,
    activate_cooldown
)

from collector.retry_handler import (
    fetch_with_retry,
    get_cooldown_seconds
)

from collector.quota_storage import (
    get_quota_connection
)


@pytest.fixture(autouse=True)
def configure_quota(monkeypatch):

    monkeypatch.setattr(
        Config, "API_QUOTA_ENABLED", True
    )

    monkeypatch.setattr(
        Config, "TRAFFIC_FLOW_DAILY_LIMIT", 3
    )

    monkeypatch.setattr(
        Config, "TRAFFIC_FLOW_MONTHLY_LIMIT", 10
    )

    monkeypatch.setattr(
        Config, "MAX_RETRIES", 2
    )

    monkeypatch.setattr(
        "collector.retry_handler.time.sleep",
        Mock()
    )


def test_request_reservation():

    assert reserve_request("traffic_flow")

    usage = get_usage("traffic_flow")

    assert usage["daily_used"] == 1
    assert usage["monthly_used"] == 1

    assert usage["daily_remaining"] == 2


def test_daily_limit():

    for _ in range(3):

        assert reserve_request("traffic_flow")

    assert not reserve_request("traffic_flow")

    assert get_usage(
        "traffic_flow"
    )["daily_used"] == 3


def test_monthly_limit(monkeypatch):

    monkeypatch.setattr(
        Config,
        "TRAFFIC_FLOW_MONTHLY_LIMIT",
        2
    )

    assert reserve_request("traffic_flow")
    assert reserve_request("traffic_flow")

    assert not reserve_request("traffic_flow")


def test_independent_api_quotas():

    assert reserve_request("traffic_flow")
    assert reserve_request("weather")
    assert reserve_request("traffic_incidents")

    for api in [
        "traffic_flow",
        "weather",
        "traffic_incidents"
    ]:

        assert get_usage(api)["daily_used"] == 1


def test_invalid_api():

    with pytest.raises(ValueError):

        reserve_request("invalid_api")


def test_disabled_quota(monkeypatch):

    monkeypatch.setattr(
        Config,
        "API_QUOTA_ENABLED",
        False
    )

    for _ in range(5):

        assert reserve_request("traffic_flow")

    assert get_usage(
        "traffic_flow"
    )["daily_used"] == 0


def test_active_cooldown():

    activate_cooldown(
        "traffic_flow",
        seconds=900
    )

    assert not reserve_request("traffic_flow")

    assert get_usage(
        "traffic_flow"
    )["daily_used"] == 0


def test_expired_cooldown():

    activate_cooldown("traffic_flow", 900)

    expired_time = (
        datetime.now(timezone.utc)
        - timedelta(seconds=10)
    ).isoformat()

    connection = get_quota_connection()

    try:

        connection.execute(
            """
            UPDATE api_cooldowns
            SET blocked_until = ?
            WHERE api_name = ?
            """,
            (expired_time, "traffic_flow")
        )

        connection.commit()

    finally:

        connection.close()

    assert reserve_request("traffic_flow")


def test_concurrent_requests():

    with ThreadPoolExecutor(
        max_workers=5
    ) as executor:

        results = list(
            executor.map(
                reserve_request,
                ["traffic_flow"] * 10
            )
        )

    assert sum(results) == 3

    assert get_usage(
        "traffic_flow"
    )["daily_used"] == 3


def test_retry_consumes_quota():

    fetch = Mock(
        side_effect=[
            requests.exceptions.Timeout(),
            {"success": True}
        ]
    )

    result = fetch_with_retry(
        fetch,
        api_name="traffic_flow"
    )

    assert result == {"success": True}
    assert fetch.call_count == 2

    assert get_usage(
        "traffic_flow"
    )["daily_used"] == 2


def test_quota_blocks_api_call():

    for _ in range(3):

        reserve_request("traffic_flow")

    fetch = Mock()

    result = fetch_with_retry(
        fetch,
        api_name="traffic_flow"
    )

    assert result is None

    fetch.assert_not_called()


def test_http_429_cooldown():

    response = requests.Response()
    response.status_code = 429
    response.headers["Retry-After"] = "120"

    fetch = Mock(
        side_effect=requests.exceptions.HTTPError(
            response=response
        )
    )

    result = fetch_with_retry(
        fetch,
        api_name="traffic_flow"
    )

    assert result is None
    assert fetch.call_count == 1

    assert not reserve_request("traffic_flow")

    assert get_usage(
        "traffic_flow"
    )["daily_used"] == 1


def test_retry_after_seconds():

    response = requests.Response()
    response.headers["Retry-After"] = "120"

    assert get_cooldown_seconds(response) == 120


def test_retry_after_http_date():

    response = requests.Response()

    future_time = (
        datetime.now(timezone.utc)
        + timedelta(seconds=120)
    )

    response.headers["Retry-After"] = format_datetime(
        future_time,
        usegmt=True
    )

    seconds = get_cooldown_seconds(response)

    assert 115 <= seconds <= 121


def test_default_cooldown():

    response = requests.Response()

    assert get_cooldown_seconds(response) == 900 