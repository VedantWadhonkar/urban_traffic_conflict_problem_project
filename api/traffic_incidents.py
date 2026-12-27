import requests
import json

from datetime import datetime, timezone
from config import Config


def fetch_traffic_incidents():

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

    try:

        response = requests.get(
            url,
            params=params,
            timeout=Config.REQUEST_TIMEOUT_SECONDS
        )

        response.raise_for_status()

        data = response.json()

        incidents = data["incidents"]

        return {
            "city": Config.CITY_NAME,
            "collected_at": datetime.now(
                timezone.utc
            ).isoformat(),
            "total_incidents": len(incidents),
            "incidents": incidents
        }

    except requests.exceptions.Timeout:
        print("Error: Incident API request timed out.")

    except requests.exceptions.HTTPError as error:
        print(
            "HTTP Error:",
            error.response.status_code
        )

    except requests.exceptions.RequestException:
        print("Error: Unable to connect to Incident API.")

    except (ValueError, KeyError):
        print("Error: Invalid incident API response.")

    return None


if __name__ == "__main__":

    print("Fetching Pune traffic incidents...")

    result = fetch_traffic_incidents()

    if result is not None:

        print("Traffic incidents fetched successfully!")

        print("Total incidents:", result["total_incidents"])

        # Display only the first three incidents
        print(json.dumps(
            result["incidents"][:3],
            indent=4
        ))

    else:
        print("Failed to fetch traffic incidents.")