import pytest

from collector import quota_storage


@pytest.fixture(autouse=True)
def isolate_quota_database(monkeypatch, tmp_path):

    monkeypatch.setattr(
        quota_storage,
        "QUOTA_DB_PATH",
        tmp_path / "test_api_quota.db"
    )