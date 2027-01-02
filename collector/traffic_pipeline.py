import time
import logging

from config import Config

from api.traffic_flow import fetch_traffic_flow

from collector.location_loader import load_locations
from collector.data_collector import process_traffic_data
from collector.raw_storage import save_raw_data

from database.traffic_repository import save_traffic_flow
from database.log_repository import save_collection_log


logger = logging.getLogger(__name__)


def collect_traffic_flow():

    if not Config.LIVE_COLLECTION_ENABLED:

        print("Live traffic collection is disabled.")

        return {
            "status": "SKIPPED",
            "successful": 0,
            "failed": 0,
            "partial": 0
        }

    locations = load_locations()

    successful = 0
    failed = 0
    partial = 0

    print("Starting traffic flow collection...")

    for location in locations:

        location_id = int(location["location_id"])
        name = location["location_name"]

        start_time = time.perf_counter()

        raw_saved = False
        records_collected = 0
        status = "FAILED"
        error_message = None

        try:

            result = fetch_traffic_flow(
                location["latitude"],
                location["longitude"]
            )

            if not result:
                raise RuntimeError("API response unavailable.")

            save_raw_data(
                source="traffic_flow",
                data=result,
                location_id=location_id
            )

            raw_saved = True

            processed_data = process_traffic_data(result)

            if not processed_data:
                raise ValueError("Traffic transformation failed.")

            save_traffic_flow(
                location_id,
                processed_data
            )

            records_collected = 1
            successful += 1
            status = "SUCCESS"

        except Exception as error:

            error_message = type(error).__name__

            if raw_saved:
                partial += 1
                status = "PARTIAL"
            else:
                failed += 1
                status = "FAILED"

        finally:

            response_time = int(
                (time.perf_counter() - start_time) * 1000
            )

            try:

                save_collection_log(
                    api_name="traffic_flow",
                    status=status,
                    records_collected=records_collected,
                    location_id=location_id,
                    response_time_ms=response_time,
                    error_message=error_message
                )

            except Exception as log_error:

                logger.error(
                    "Logging failed for location %s: %s",
                    location_id,
                    type(log_error).__name__
                )

            print(f"{name}: {status}")

            time.sleep(
                Config.API_REQUEST_DELAY_SECONDS
            )

    summary = {
        "status": (
            "SUCCESS" if successful == len(locations)
            and locations else
            "PARTIAL" if successful or partial else
            "FAILED"
        ),
        "total_locations": len(locations),
        "successful": successful,
        "failed": failed,
        "partial": partial
    }

    return summary


if __name__ == "__main__":

    result = collect_traffic_flow()

    print("\nCollection Summary:")
    print(result)