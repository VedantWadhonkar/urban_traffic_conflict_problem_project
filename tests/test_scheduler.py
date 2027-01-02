from unittest.mock import Mock

from config import Config
from collector import scheduler as scheduler_module


def test_scheduler_job_count():

    scheduler = scheduler_module.create_scheduler()

    assert len(scheduler.get_jobs()) == 3


def test_scheduler_job_ids():

    scheduler = scheduler_module.create_scheduler()

    job_ids = {
        job.id for job in scheduler.get_jobs()
    }

    assert job_ids == {
        "traffic_flow",
        "traffic_incidents",
        "weather"
    }


def test_scheduler_intervals():

    scheduler = scheduler_module.create_scheduler()

    expected_intervals = {
        "traffic_flow":
            Config.TRAFFIC_FLOW_INTERVAL_MINUTES,

        "traffic_incidents":
            Config.TRAFFIC_INCIDENT_INTERVAL_MINUTES,

        "weather":
            Config.WEATHER_INTERVAL_MINUTES
    }

    for job in scheduler.get_jobs():

        actual_minutes = (
            job.trigger.interval.total_seconds() / 60
        )

        assert actual_minutes == expected_intervals[job.id]


def test_collection_disabled(monkeypatch):

    monkeypatch.setattr(
        Config, "LIVE_COLLECTION_ENABLED", False
    )

    collector = Mock()

    scheduler_module.run_collection(
        "Test Collection",
        collector
    )

    collector.assert_not_called()


def test_collection_enabled(monkeypatch):

    monkeypatch.setattr(
        Config, "LIVE_COLLECTION_ENABLED", True
    )

    collector = Mock(
        return_value={"status": "SUCCESS"}
    )

    scheduler_module.run_collection(
        "Test Collection",
        collector
    )

    collector.assert_called_once()


def test_collection_failure(monkeypatch):

    monkeypatch.setattr(
        Config, "LIVE_COLLECTION_ENABLED", True
    )

    collector = Mock(
        side_effect=RuntimeError(
            "Synthetic collection failure"
        )
    )

    scheduler_module.run_collection(
        "Test Collection",
        collector
    )

    collector.assert_called_once()


def test_scheduler_disabled_start(monkeypatch):

    monkeypatch.setattr(
        Config, "LIVE_COLLECTION_ENABLED", False
    )

    scheduler = Mock()

    scheduler.get_jobs.return_value = [
        Mock(), Mock(), Mock()
    ]

    monkeypatch.setattr(
        scheduler_module,
        "create_scheduler",
        Mock(return_value=scheduler)
    )

    scheduler_module.start_scheduler()

    scheduler.start.assert_not_called()