import requests
import json

from datetime import datetime, timezone
from config import Config
from collector.retry_handler import fetch_with_retry


def _fetch_traffic_incidents():

    Config.validate()

    url = (
        f"{Config.TOMTOM_BASE_URL}"
        "/traffic/services/5/incidentDetails"
    )

    params = {
        "key": Config.TOMTOM_API_KEY,
        "bbox": Config.PUNE_BOUNDING_BOX,
        "language": "en-GB",
        "timeValidityFilter": "present",
        "fields": (
            "{incidents{type,geometry{type,coordinates},"
            "properties{id,iconCategory,magnitudeOfDelay,"
            "events{description,code,iconCategory},"
            "startTime,endTime,from,to,length,delay,"
            "roadNumbers,timeValidity}}}"
        )
    }

    response = requests.get(
        url,
        params=params,
        timeout=Config.REQUEST_TIMEOUT_SECONDS
    )

    response.raise_for_status()

    data = response.json()

    incidents = data.get("incidents")

    if not isinstance(incidents, list):

        raise ValueError(
            "Invalid incident API response."
        )

    return {
        "city": Config.CITY_NAME,
        "collected_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "total_incidents": len(incidents),
        "incidents": incidents,
        "raw_response": data
    }

def fetch_traffic_incidents():

    return fetch_with_retry(
        _fetch_traffic_incidents,
        api_name="traffic_incidents"
    )


if __name__ == "__main__":

    print("Fetching Pune traffic incidents...")

    result = fetch_traffic_incidents()

    if result is not None:

        print("Traffic incidents fetched successfully!")

        print(
            "Total incidents:",
            result["total_incidents"]
        )

        print(json.dumps(
            result["incidents"][:3],
            indent=4
        ))

    else:

        print("Failed to fetch traffic incidents.")