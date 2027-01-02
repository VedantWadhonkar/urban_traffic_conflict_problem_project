import logging

from apscheduler.schedulers.blocking import BlockingScheduler

from config import Config

from collector.traffic_pipeline import collect_traffic_flow
from collector.incident_pipeline import collect_traffic_incidents
from collector.weather_pipeline import collect_weather


logger = logging.getLogger(__name__)


def run_collection(name, collector):

    if not Config.LIVE_COLLECTION_ENABLED:

        logger.info(
            "%s collection skipped. Live collection disabled.",
            name
        )

        return

    try:

        logger.info(
            "Starting %s collection.",
            name
        )

        result = collector()

        logger.info(
            "%s collection result: %s",
            name,
            result
        )

    except Exception as error:

        logger.error(
            "%s collection failed: %s",
            name,
            type(error).__name__
        )


def create_scheduler():

    scheduler = BlockingScheduler(
        timezone="UTC",
        job_defaults={
            "coalesce": True,
            "max_instances": 1,
            "misfire_grace_time": 60
        }
    )

    scheduler.add_job(
        run_collection,
        trigger="interval",
        minutes=Config.TRAFFIC_FLOW_INTERVAL_MINUTES,
        args=["Traffic Flow", collect_traffic_flow],
        id="traffic_flow",
        name="Traffic Flow Collection",
        replace_existing=True
    )

    scheduler.add_job(
        run_collection,
        trigger="interval",
        minutes=Config.TRAFFIC_INCIDENT_INTERVAL_MINUTES,
        args=["Traffic Incidents", collect_traffic_incidents],
        id="traffic_incidents",
        name="Traffic Incident Collection",
        replace_existing=True
    )

    scheduler.add_job(
        run_collection,
        trigger="interval",
        minutes=Config.WEATHER_INTERVAL_MINUTES,
        args=["Weather", collect_weather],
        id="weather",
        name="Weather Collection",
        replace_existing=True
    )

    return scheduler


def start_scheduler():

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(message)s"
        )
    )

    scheduler = create_scheduler()

    print("=" * 50)
    print("URBAN TRAFFIC DATA COLLECTION SCHEDULER")
    print("=" * 50)

    print(
        "Traffic Flow:",
        Config.TRAFFIC_FLOW_INTERVAL_MINUTES,
        "minutes"
    )

    print(
        "Traffic Incidents:",
        Config.TRAFFIC_INCIDENT_INTERVAL_MINUTES,
        "minutes"
    )

    print(
        "Weather:",
        Config.WEATHER_INTERVAL_MINUTES,
        "minutes"
    )

    print(
        "Live Collection:",
        Config.LIVE_COLLECTION_ENABLED
    )

    print(
        "Scheduled Jobs:",
        len(scheduler.get_jobs())
    )

    if not Config.LIVE_COLLECTION_ENABLED:

        print("\nScheduler configuration successful.")
        print("Live collection is disabled.")
        print("Scheduler will not start.")

        return

    print("\nStarting automated collection...")
    print("Press Ctrl+C to stop.")

    try:

        scheduler.start()

    except (KeyboardInterrupt, SystemExit):

        if scheduler.running:

            scheduler.shutdown(wait=True)

        print("\nScheduler stopped safely.")


if __name__ == "__main__":

    start_scheduler()