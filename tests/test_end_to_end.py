import json
import pytest
import requests

from uuid import uuid4
from unittest.mock import Mock
from datetime import datetime, timezone

from config import Config

from collector import traffic_pipeline
from collector import incident_pipeline
from collector import weather_pipeline
from collector import retry_handler

from collector.raw_storage import save_raw_data
from database.connection import get_db_connection


@pytest.fixture
def integration_setup(monkeypatch, tmp_path):

    monkeypatch.setattr(
        Config, "LIVE_COLLECTION_ENABLED", True
    )

    monkeypatch.setattr(
        Config, "TOMTOM_API_KEY", "SYNTHETIC_KEY"
    )

    monkeypatch.setattr(
        Config, "API_REQUEST_DELAY_SECONDS", 0
    )

    monkeypatch.setattr(
        Config, "MAX_RETRIES", 2
    )

    monkeypatch.setattr(
        retry_handler.time, "sleep", Mock()
    )

    # Prevent unintended external HTTP requests
    http_mock = Mock(
        side_effect=AssertionError(
            "Unexpected HTTP request"
        )
    )

    monkeypatch.setattr(
        requests, "get", http_mock
    )

    cleanup_records = []

    def temporary_raw_storage(**kwargs):

        return save_raw_data(
            **kwargs,
            base_dir=tmp_path,
            synthetic=True
        )

    def track_insert(function, table, column):

        def wrapper(*args, **kwargs):

            record_id = function(*args, **kwargs)

            cleanup_records.append(
                (table, column, record_id)
            )

            return record_id

        return wrapper

    modules = [
        traffic_pipeline,
        incident_pipeline,
        weather_pipeline
    ]

    for module in modules:

        monkeypatch.setattr(
            module,
            "save_raw_data",
            temporary_raw_storage
        )

        monkeypatch.setattr(
            module,
            "save_collection_log",
            track_insert(
                module.save_collection_log,
                "collection_logs",
                "log_id"
            )
        )

    monkeypatch.setattr(
        traffic_pipeline,
        "save_traffic_flow",
        track_insert(
            traffic_pipeline.save_traffic_flow,
            "traffic_flow",
            "flow_id"
        )
    )

    monkeypatch.setattr(
        weather_pipeline,
        "save_weather_data",
        track_insert(
            weather_pipeline.save_weather_data,
            "weather_data",
            "weather_id"
        )
    )

    try:

        yield http_mock, cleanup_records, tmp_path

    finally:

        connection = get_db_connection()
        cursor = connection.cursor()

        try:

            for table, column, value in reversed(
                cleanup_records
            ):

                cursor.execute(
                    f"DELETE FROM {table} "
                    f"WHERE {column} = %s",
                    (value,)
                )

            connection.commit()

            print("\nSynthetic database records removed.")

        finally:

            cursor.close()
            connection.close()


def mock_response(http_mock, payload):

    response = Mock()
    response.json.return_value = payload

    http_mock.side_effect = [
        requests.exceptions.Timeout(),
        response
    ]


def query_record(query, parameters):

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(query, parameters)

        return cursor.fetchone()

    finally:

        cursor.close()
        connection.close()


def verify_raw_file(directory, payload):

    files = list(directory.rglob("*.json"))

    assert len(files) == 1

    with files[0].open(
        encoding="utf-8"
    ) as file:

        saved_data = json.load(file)

    assert saved_data["raw_response"] == payload


def verify_log(records, api_name):

    log_ids = [
        value
        for table, column, value in records
        if table == "collection_logs"
    ]

    assert len(log_ids) == 1

    record = query_record(
        """
        SELECT api_name, status, records_collected
        FROM collection_logs
        WHERE log_id = %s
        """,
        (log_ids[0],)
    )

    assert record == (api_name, "SUCCESS", 1)


def test_traffic_end_to_end(
    integration_setup, monkeypatch
):

    http_mock, records, directory = integration_setup

    monkeypatch.setattr(
        traffic_pipeline,
        "load_locations",
        lambda: [
            {
                "location_id": 1,
                "location_name": "Synthetic Location",
                "latitude": 18.5308,
                "longitude": 73.8475
            }
        ]
    )

    payload = {
        "flowSegmentData": {
            "frc": "FRC3",
            "currentSpeed": 25,
            "freeFlowSpeed": 50,
            "currentTravelTime": 720,
            "freeFlowTravelTime": 360,
            "confidence": 0.95,
            "roadClosure": False
        }
    }

    mock_response(http_mock, payload)

    result = traffic_pipeline.collect_traffic_flow()

    assert result["status"] == "SUCCESS"
    assert result["successful"] == 1
    assert http_mock.call_count == 2

    flow_id = next(
        value
        for table, column, value in records
        if table == "traffic_flow"
    )

    record = query_record(
        """
        SELECT current_speed,
               congestion_percentage,
               congestion_level,
               delay_seconds
        FROM traffic_flow
        WHERE flow_id = %s
        """,
        (flow_id,)
    )

    assert record is not None
    assert float(record[0]) == 25
    assert float(record[1]) == 50
    assert record[2] == "High"
    assert record[3] == 360

    verify_raw_file(directory, payload)
    verify_log(records, "traffic_flow")

    print("\nTraffic end-to-end test passed!")


def test_incident_end_to_end(integration_setup):

    http_mock, records, directory = integration_setup

    incident_id = f"TEST-E2E-{uuid4().hex}"

    records.append(
        (
            "traffic_incidents",
            "incident_id",
            incident_id
        )
    )

    payload = {
        "incidents": [
            {
                "geometry": {
                    "type": "LineString",
                    "coordinates": [
                        [73.8475, 18.5308],
                        [73.8480, 18.5310]
                    ]
                },
                "properties": {
                    "id": incident_id,
                    "iconCategory": 6,
                    "magnitudeOfDelay": 2,
                    "events": [
                        {
                            "description":
                                "Stationary traffic"
                        }
                    ],
                    "startTime": None,
                    "endTime": None,
                    "from": "Test Road A",
                    "to": "Test Road B",
                    "length": 500,
                    "delay": 180,
                    "roadNumbers": ["TEST-ROAD"],
                    "timeValidity": "present"
                }
            }
        ]
    }

    mock_response(http_mock, payload)

    result = (
        incident_pipeline.collect_traffic_incidents()
    )

    assert result["status"] == "SUCCESS"
    assert result["records_collected"] == 1
    assert http_mock.call_count == 2

    record = query_record(
        """
        SELECT incident_id, description, delay_seconds
        FROM traffic_incidents
        WHERE incident_id = %s
        """,
        (incident_id,)
    )

    assert record is not None
    assert record[0] == incident_id
    assert record[1] == "Stationary traffic"
    assert record[2] == 180

    verify_raw_file(directory, payload)
    verify_log(records, "traffic_incidents")

    print("\nIncident end-to-end test passed!")


def test_weather_end_to_end(integration_setup):

    http_mock, records, directory = integration_setup

    now = datetime.now(timezone.utc)

    current_time = now.strftime("%Y-%m-%dT%H:%M")
    hourly_time = now.strftime("%Y-%m-%dT%H:00")

    payload = {
        "current": {
            "time": current_time,
            "interval": 900,
            "temperature_2m": 25.5,
            "relative_humidity_2m": 60,
            "precipitation": 2.5,
            "rain": 2.5,
            "weather_code": 61,
            "cloud_cover": 80,
            "wind_speed_10m": 12.5,
            "wind_gusts_10m": 20.5,
            "surface_pressure": 954.5
        },
        "current_units": {},
        "hourly": {
            "time": [hourly_time],
            "visibility": [8000]
        }
    }

    mock_response(http_mock, payload)

    result = weather_pipeline.collect_weather()

    assert result["status"] == "SUCCESS"
    assert result["records_collected"] == 1
    assert http_mock.call_count == 2

    weather_id = next(
        value
        for table, column, value in records
        if table == "weather_data"
    )

    record = query_record(
        """
        SELECT temperature,
               humidity,
               weather_condition,
               visibility_km
        FROM weather_data
        WHERE weather_id = %s
        """,
        (weather_id,)
    )

    assert record is not None
    assert float(record[0]) == 25.5
    assert float(record[1]) == 60
    assert record[2] == "Rain"
    assert float(record[3]) == 8.0

    verify_raw_file(directory, payload)
    verify_log(records, "weather")

    print("\nWeather end-to-end test passed!")