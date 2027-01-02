import json

from datetime import datetime, timezone
from api.weather import fetch_weather
from config import Config


def get_weather_condition(code):

    if code == 0:
        return "Clear Sky"

    elif code in [1, 2, 3]:
        return "Cloudy"

    elif code in [45, 48]:
        return "Fog"

    elif code in [51, 53, 55, 56, 57]:
        return "Drizzle"

    elif code in [61, 63, 65, 66, 67]:
        return "Rain"

    elif code in [71, 73, 75, 77, 85, 86]:
        return "Snow"

    elif code in [80, 81, 82]:
        return "Rain Showers"

    elif code in [95, 96, 99]:
        return "Thunderstorm"

    return "Unknown"


def process_weather_data(result):

    weather = result["weather_data"]

    hourly = result.get("hourly_data", {})

    weather_time = datetime.fromisoformat(
        weather["time"]
    ).replace(tzinfo=timezone.utc)

    visibility = None
    visibility_time = None

    # Select the latest hourly value at or
    # before the current weather timestamp
    for time, value in zip(
        hourly.get("time", []),
        hourly.get("visibility", [])
    ):

        hour_time = datetime.fromisoformat(
            time
        ).replace(tzinfo=timezone.utc)

        if hour_time <= weather_time:

            if (
                visibility_time is None
                or hour_time > visibility_time
            ):
                visibility = value
                visibility_time = hour_time

    return {
        "city": result["city"],
        "collected_at": result["collected_at"],
        "weather_time": weather_time.isoformat(),
        "latitude": result["latitude"],
        "longitude": result["longitude"],
        "temperature": weather["temperature_2m"],
        "humidity": weather["relative_humidity_2m"],
        "precipitation": weather["precipitation"],
        "rainfall": weather["rain"],
        "weather_code": weather["weather_code"],
        "weather_condition": get_weather_condition(
            weather["weather_code"]
        ),
        "cloud_cover": weather["cloud_cover"],
        "wind_speed": weather["wind_speed_10m"],
        "wind_gusts": weather["wind_gusts_10m"],
        "surface_pressure": weather["surface_pressure"],
        "visibility_meters": visibility,
        "visibility_km": (
            round(visibility / 1000, 2)
            if visibility is not None else None
        ),
        "visibility_time": (
            visibility_time.isoformat()
            if visibility_time else None
        )
    }


if __name__ == "__main__":

    result = fetch_weather(
        Config.CITY_LATITUDE,
        Config.CITY_LONGITUDE
    )

    if result is not None:

        processed_data = process_weather_data(result)

        print("Weather data processed successfully!")

        print(json.dumps(processed_data, indent=4))

    else:

        print("Weather data collection failed.")