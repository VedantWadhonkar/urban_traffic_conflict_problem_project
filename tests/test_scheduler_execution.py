from threading import Event
from unittest.mock import Mock

from apscheduler.schedulers.background import BackgroundScheduler

from config import Config
from collector.scheduler import run_collection


def test_actual_scheduled_execution(monkeypatch):

    monkeypatch.setattr(
        Config, "LIVE_COLLECTION_ENABLED", True
    )

    completed = Event()

    def synthetic_collection():

        completed.set()

        return {
            "status": "SUCCESS",
            "records_collected": 1
        }

    collector = Mock(
        side_effect=synthetic_collection
    )

    scheduler = BackgroundScheduler(
        timezone="UTC"
    )

    scheduler.add_job(
        run_collection,
        trigger="interval",
        seconds=1,
        args=["Synthetic Collection", collector],
        id="synthetic_test",
        max_instances=1
    )

    try:

        scheduler.start()

        assert completed.wait(timeout=5), (
            "Scheduled collection did not execute."
        )

        assert collector.call_count >= 1

        print("\nActual scheduler execution passed!")

    finally:

        if scheduler.running:
            scheduler.shutdown(wait=True)


def test_scheduled_collection_protection(monkeypatch):

    monkeypatch.setattr(
        Config, "LIVE_COLLECTION_ENABLED", False
    )

    collector = Mock()

    run_collection(
        "Protected Collection",
        collector
    )

    collector.assert_not_called()

    print("\nLive collection protection passed!")