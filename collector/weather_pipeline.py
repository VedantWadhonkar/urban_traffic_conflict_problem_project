import time
import logging

from config import Config

from api.weather import fetch_weather
from collector.weather_collector import process_weather_data
from collector.raw_storage import save_raw_data

from database.weather_repository import save_weather_data
from database.log_repository import save_collection_log


logger = logging.getLogger(__name__)


def collect_weather():

    if not Config.LIVE_COLLECTION_ENABLED:

        print("Live weather collection is disabled.")

        return {
            "status": "SKIPPED",
            "records_collected": 0
        }

    start_time = time.perf_counter()

    raw_saved = False
    records_collected = 0
    status = "FAILED"
    error_message = None

    try:

        result = fetch_weather(
            Config.CITY_LATITUDE,
            Config.CITY_LONGITUDE
        )

        if not result:
            raise RuntimeError("Weather API response unavailable.")

        save_raw_data(
            source="weather",
            data=result
        )

        raw_saved = True

        processed_data = process_weather_data(result)

        if not processed_data:
            raise ValueError("Weather transformation failed.")

        save_weather_data(processed_data)

        records_collected = 1
        status = "SUCCESS"

    except Exception as error:

        error_message = type(error).__name__

        status = "PARTIAL" if raw_saved else "FAILED"

    finally:

        response_time = int(
            (time.perf_counter() - start_time) * 1000
        )

        try:

            save_collection_log(
                api_name="weather",
                status=status,
                records_collected=records_collected,
                response_time_ms=response_time,
                error_message=error_message
            )

        except Exception as log_error:

            logger.error(
                "Weather logging failed: %s",
                type(log_error).__name__
            )

    return {
        "status": status,
        "records_collected": records_collected
    }


if __name__ == "__main__":

    result = collect_weather()

    print("\nWeather Collection Summary:")
    print(result)