from unittest.mock import Mock

from config import Config
from collector import traffic_pipeline as pipeline


def test_live_collection_disabled(monkeypatch):

    monkeypatch.setattr(
        Config, "LIVE_COLLECTION_ENABLED", False
    )

    fetch = Mock()

    monkeypatch.setattr(
        pipeline, "fetch_traffic_flow", fetch
    )

    result = pipeline.collect_traffic_flow()

    assert result["status"] == "SKIPPED"

    fetch.assert_not_called()

    print("\nLive collection protection passed!")


def setup_pipeline(monkeypatch):

    monkeypatch.setattr(
        Config, "LIVE_COLLECTION_ENABLED", True
    )

    monkeypatch.setattr(
        Config, "API_REQUEST_DELAY_SECONDS", 0
    )

    locations = [
        {
            "location_id": 1,
            "location_name": "Test Location",
            "latitude": 18.5308,
            "longitude": 73.8475
        }
    ]

    monkeypatch.setattr(
        pipeline, "load_locations",
        Mock(return_value=locations)
    )

    mocks = {
        "fetch_traffic_flow": Mock(
            return_value={"synthetic": True}
        ),
        "save_raw_data": Mock(),
        "process_traffic_data": Mock(
            return_value={"current_speed": 25}
        ),
        "save_traffic_flow": Mock(return_value=1),
        "save_collection_log": Mock(return_value=1)
    }

    for name, mock in mocks.items():

        monkeypatch.setattr(
            pipeline, name, mock
        )

    return mocks


def test_successful_collection(monkeypatch):

    mocks = setup_pipeline(monkeypatch)

    result = pipeline.collect_traffic_flow()

    assert result["status"] == "SUCCESS"
    assert result["successful"] == 1
    assert result["failed"] == 0

    mocks["fetch_traffic_flow"].assert_called_once()
    mocks["save_raw_data"].assert_called_once()
    mocks["process_traffic_data"].assert_called_once()
    mocks["save_traffic_flow"].assert_called_once()
    mocks["save_collection_log"].assert_called_once()

    assert (
        mocks["save_collection_log"]
        .call_args.kwargs["status"] == "SUCCESS"
    )

    print("\nSuccessful collection test passed!")


def test_api_failure(monkeypatch):

    mocks = setup_pipeline(monkeypatch)

    mocks["fetch_traffic_flow"].return_value = None

    result = pipeline.collect_traffic_flow()

    assert result["status"] == "FAILED"
    assert result["failed"] == 1

    mocks["save_raw_data"].assert_not_called()
    mocks["save_traffic_flow"].assert_not_called()

    assert (
        mocks["save_collection_log"]
        .call_args.kwargs["status"] == "FAILED"
    )

    print("\nAPI failure test passed!")


def test_database_failure(monkeypatch):

    mocks = setup_pipeline(monkeypatch)

    mocks["save_traffic_flow"].side_effect = (
        RuntimeError("Synthetic database failure")
    )

    result = pipeline.collect_traffic_flow()

    assert result["status"] == "PARTIAL"
    assert result["partial"] == 1

    mocks["save_raw_data"].assert_called_once()

    assert (
        mocks["save_collection_log"]
        .call_args.kwargs["status"] == "PARTIAL"
    )

    print("\nDatabase failure test passed!")