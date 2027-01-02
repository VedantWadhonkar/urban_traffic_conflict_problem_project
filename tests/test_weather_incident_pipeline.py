import pytest

from unittest.mock import Mock

from config import Config
from collector import weather_pipeline as weather
from collector import incident_pipeline as incident


@pytest.mark.parametrize(
    "module, collector, fetch_name",
    [
        (weather, weather.collect_weather,
         "fetch_weather"),

        (incident, incident.collect_traffic_incidents,
         "fetch_traffic_incidents")
    ]
)
def test_collection_disabled(
    monkeypatch, module, collector, fetch_name
):

    monkeypatch.setattr(
        Config, "LIVE_COLLECTION_ENABLED", False
    )

    fetch = Mock()

    monkeypatch.setattr(module, fetch_name, fetch)

    result = collector()

    assert result["status"] == "SKIPPED"

    fetch.assert_not_called()


def setup_weather(monkeypatch):

    monkeypatch.setattr(
        Config, "LIVE_COLLECTION_ENABLED", True
    )

    mocks = {
        "fetch_weather": Mock(
            return_value={"synthetic": True}
        ),

        "save_raw_data": Mock(),

        "process_weather_data": Mock(
            return_value={"temperature": 25}
        ),

        "save_weather_data": Mock(return_value=1),

        "save_collection_log": Mock(return_value=1)
    }

    for name, mock in mocks.items():

        monkeypatch.setattr(weather, name, mock)

    return mocks


def setup_incident(monkeypatch):

    monkeypatch.setattr(
        Config, "LIVE_COLLECTION_ENABLED", True
    )

    mocks = {
        "fetch_traffic_incidents": Mock(
            return_value={
                "incidents": [{"id": "TEST001"}]
            }
        ),

        "save_raw_data": Mock(),

        "save_traffic_incidents": Mock(
            return_value=1
        ),

        "save_collection_log": Mock(return_value=1)
    }

    for name, mock in mocks.items():

        monkeypatch.setattr(incident, name, mock)

    return mocks


def test_weather_success(monkeypatch):

    mocks = setup_weather(monkeypatch)

    result = weather.collect_weather()

    assert result["status"] == "SUCCESS"
    assert result["records_collected"] == 1

    mocks["save_raw_data"].assert_called_once()
    mocks["save_weather_data"].assert_called_once()
    mocks["save_collection_log"].assert_called_once()


def test_weather_api_failure(monkeypatch):

    mocks = setup_weather(monkeypatch)

    mocks["fetch_weather"].return_value = None

    result = weather.collect_weather()

    assert result["status"] == "FAILED"
    assert result["records_collected"] == 0

    mocks["save_raw_data"].assert_not_called()
    mocks["save_weather_data"].assert_not_called()


def test_weather_database_failure(monkeypatch):

    mocks = setup_weather(monkeypatch)

    mocks["save_weather_data"].side_effect = (
        RuntimeError("Synthetic database failure")
    )

    result = weather.collect_weather()

    assert result["status"] == "PARTIAL"
    assert result["records_collected"] == 0


def test_incident_success(monkeypatch):

    mocks = setup_incident(monkeypatch)

    result = incident.collect_traffic_incidents()

    assert result["status"] == "SUCCESS"
    assert result["records_collected"] == 1

    mocks["save_raw_data"].assert_called_once()
    mocks["save_traffic_incidents"].assert_called_once()
    mocks["save_collection_log"].assert_called_once()


def test_incident_api_failure(monkeypatch):

    mocks = setup_incident(monkeypatch)

    mocks["fetch_traffic_incidents"].return_value = None

    result = incident.collect_traffic_incidents()

    assert result["status"] == "FAILED"
    assert result["records_collected"] == 0

    mocks["save_raw_data"].assert_not_called()
    mocks["save_traffic_incidents"].assert_not_called()


def test_incident_database_failure(monkeypatch):

    mocks = setup_incident(monkeypatch)

    mocks["save_traffic_incidents"].side_effect = (
        RuntimeError("Synthetic database failure")
    )

    result = incident.collect_traffic_incidents()

    assert result["status"] == "PARTIAL"
    assert result["records_collected"] == 0


def test_empty_incidents(monkeypatch):

    mocks = setup_incident(monkeypatch)

    mocks["fetch_traffic_incidents"].return_value = {
        "incidents": []
    }

    result = incident.collect_traffic_incidents()

    assert result["status"] == "SUCCESS"
    assert result["records_collected"] == 0

    mocks["save_raw_data"].assert_called_once()
    mocks["save_traffic_incidents"].assert_not_called()