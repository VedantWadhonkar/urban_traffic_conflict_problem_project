import pytest
import requests

from unittest.mock import Mock

from config import Config
from api import traffic_flow
from api import traffic_incidents
from api import weather
from collector import retry_handler


API_CASES = [
    (
        traffic_flow,
        traffic_flow.fetch_traffic_flow,
        (18.5308, 73.8475),
        {
            "flowSegmentData": {
                "currentSpeed": 25,
                "freeFlowSpeed": 40,
                "confidence": 1
            }
        }
    ),
    (
        traffic_incidents,
        traffic_incidents.fetch_traffic_incidents,
        (),
        {"incidents": []}
    ),
    (
        weather,
        weather.fetch_weather,
        (18.5204, 73.8567),
        {
            "current": {
                "temperature_2m": 25
            },
            "current_units": {},
            "hourly": {}
        }
    )
]


@pytest.fixture(autouse=True)
def setup_config(monkeypatch):

    monkeypatch.setattr(
        Config, "MAX_RETRIES", 2
    )

    monkeypatch.setattr(
        Config, "RETRY_DELAY_SECONDS", 5
    )

    monkeypatch.setattr(
        Config, "TOMTOM_API_KEY", "SYNTHETIC_KEY"
    )

    monkeypatch.setattr(
        retry_handler.time, "sleep", Mock()
    )


@pytest.mark.parametrize(
    "module, fetch, args, payload",
    API_CASES
)
def test_api_retry_success(
    monkeypatch, module, fetch, args, payload
):

    response = Mock()
    response.json.return_value = payload

    request_mock = Mock(
        side_effect=[
            requests.exceptions.Timeout(),
            response
        ]
    )

    monkeypatch.setattr(
        module.requests, "get", request_mock
    )

    result = fetch(*args)

    assert result is not None
    assert result["raw_response"] == payload
    assert request_mock.call_count == 2


@pytest.mark.parametrize(
    "module, fetch, args, payload",
    API_CASES
)
def test_api_retry_exhausted(
    monkeypatch, module, fetch, args, payload
):

    request_mock = Mock(
        side_effect=requests.exceptions.Timeout()
    )

    monkeypatch.setattr(
        module.requests, "get", request_mock
    )

    result = fetch(*args)

    assert result is None
    assert request_mock.call_count == 3


@pytest.mark.parametrize(
    "module, fetch, args, payload",
    API_CASES
)
@pytest.mark.parametrize(
    "status_code", [401, 403, 429]
)
def test_api_non_retryable(
    monkeypatch, module, fetch,
    args, payload, status_code
):

    response = requests.Response()
    response.status_code = status_code

    request_mock = Mock(
        side_effect=requests.exceptions.HTTPError(
            response=response
        )
    )

    monkeypatch.setattr(
        module.requests, "get", request_mock
    )

    result = fetch(*args)

    assert result is None
    assert request_mock.call_count == 1