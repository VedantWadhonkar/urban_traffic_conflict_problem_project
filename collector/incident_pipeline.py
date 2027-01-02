import time
import logging

from config import Config

from api.traffic_incidents import fetch_traffic_incidents
from collector.raw_storage import save_raw_data

from database.incident_repository import save_traffic_incidents
from database.log_repository import save_collection_log


logger = logging.getLogger(__name__)


def collect_traffic_incidents():

    if not Config.LIVE_COLLECTION_ENABLED:

        print("Live incident collection is disabled.")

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

        result = fetch_traffic_incidents()

        if not result:
            raise RuntimeError("Incident API response unavailable.")

        incidents = result.get("incidents")

        if not isinstance(incidents, list):
            raise ValueError("Invalid incident response.")

        save_raw_data(
            source="traffic_incidents",
            data=result
        )

        raw_saved = True

        if incidents:

            records_collected = save_traffic_incidents(
                result
            )

        if records_collected == len(incidents):

            status = "SUCCESS"

        else:

            status = "PARTIAL"
            error_message = "Incident record count mismatch."

    except Exception as error:

        error_message = type(error).__name__

        status = "PARTIAL" if raw_saved else "FAILED"

    finally:

        response_time = int(
            (time.perf_counter() - start_time) * 1000
        )

        try:

            save_collection_log(
                api_name="traffic_incidents",
                status=status,
                records_collected=records_collected,
                response_time_ms=response_time,
                error_message=error_message
            )

        except Exception as log_error:

            logger.error(
                "Incident logging failed: %s",
                type(log_error).__name__
            )

    return {
        "status": status,
        "records_collected": records_collected
    }


if __name__ == "__main__":

    result = collect_traffic_incidents()

    print("\nIncident Collection Summary:")
    print(result)