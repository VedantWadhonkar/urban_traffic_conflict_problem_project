import requests
import json

from datetime import datetime, timezone
from config import Config


def fetch_traffic_flow(latitude, longitude):
    """
    Fetch traffic flow information for a given location.
    """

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

    try:
        response = requests.get(
            url,
            params=params,
            timeout=Config.REQUEST_TIMEOUT_SECONDS
        )

        response.raise_for_status()

        data = response.json()

        if "flowSegmentData" not in data:
            raise ValueError(
                "Traffic flow data missing in API response."
            )

        return {
            "collected_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "latitude": latitude,
            "longitude": longitude,
            "traffic_data": data["flowSegmentData"]
        }

    except requests.exceptions.Timeout:
        print("Error: API request timed out.")

    except requests.exceptions.HTTPError as error:
        print(
            "HTTP Error:",
            error.response.status_code
        )

    except requests.exceptions.RequestException:
        print("Error: Unable to connect to TomTom API.")

    except ValueError:
        print("Error: Invalid traffic API response.")

    return None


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