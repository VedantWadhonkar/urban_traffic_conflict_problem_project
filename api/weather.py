import requests
import json

from datetime import datetime, timezone
from config import Config
from collector.retry_handler import fetch_with_retry


def _fetch_weather(latitude, longitude):

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "precipitation,"
            "rain,"
            "weather_code,"
            "cloud_cover,"
            "wind_speed_10m,"
            "wind_gusts_10m,"
            "surface_pressure"
        ),
        "hourly": "visibility",
        "forecast_days": 1,
        "timezone": "UTC"
    }

    response = requests.get(
        Config.WEATHER_API_URL,
        params=params,
        timeout=Config.REQUEST_TIMEOUT_SECONDS
    )

    response.raise_for_status()

    data = response.json()

    if not isinstance(data.get("current"), dict):

        raise ValueError(
            "Invalid weather API response."
        )

    return {
        "city": Config.CITY_NAME,
        "collected_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "latitude": latitude,
        "longitude": longitude,
        "weather_data": data["current"],
        "weather_units": data.get(
            "current_units", {}
        ),
        "hourly_data": data.get(
            "hourly", {}
        ),
        "raw_response": data
    }


def fetch_weather(latitude, longitude):

    return fetch_with_retry(
        _fetch_weather,
        latitude,
        longitude,
        api_name="weather"
    )

if __name__ == "__main__":

    print("Fetching Pune weather data...")

    result = fetch_weather(
        Config.CITY_LATITUDE,
        Config.CITY_LONGITUDE
    )

    if result is not None:

        print("Weather data fetched successfully!")

        print(json.dumps(result, indent=4))

    else:

        print("Failed to fetch weather data.")