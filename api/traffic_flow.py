import requests
import json

from datetime import datetime, timezone
from config import Config
from collector.retry_handler import fetch_with_retry


def _fetch_traffic_flow(latitude, longitude):

    Config.validate()

    url = (
        f"{Config.TOMTOM_BASE_URL}"
        "/traffic/services/4/flowSegmentData/"
        "absolute/10/json"
    )

    params = {
        "key": Config.TOMTOM_API_KEY,
        "point": f"{latitude},{longitude}",
        "unit": "KMPH"
    }

    response = requests.get(
        url,
        params=params,
        timeout=Config.REQUEST_TIMEOUT_SECONDS
    )

    response.raise_for_status()

    data = response.json()

    if not isinstance(
        data.get("flowSegmentData"), dict
    ):
        raise ValueError(
            "Traffic flow data missing."
        )

    return {
        "collected_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "latitude": latitude,
        "longitude": longitude,
        "traffic_data": data["flowSegmentData"],
        "raw_response": data
    }


def fetch_traffic_flow(latitude, longitude):

    return fetch_with_retry(
        _fetch_traffic_flow,
        latitude,
        longitude,
        api_name="traffic_flow"
    )


if __name__ == "__main__":

    print("Connecting to TomTom Traffic API...")

    result = fetch_traffic_flow(
        Config.CITY_LATITUDE,
        Config.CITY_LONGITUDE
    )

    if result is not None:

        print("Traffic data fetched successfully!")
        print(json.dumps(result, indent=4))

    else:

        print("Failed to fetch traffic data.")