import json
import pytest

from config import Config
from collector.raw_storage import save_raw_data


@pytest.mark.parametrize(
    "source",
    [
        "traffic_flow",
        "traffic_incidents",
        "weather"
    ]
)
def test_raw_storage(tmp_path, source):

    sample_data = {
        "city": "Pune",
        "synthetic": True,
        "sample_value": 25
    }

    file_path = save_raw_data(
        source=source,
        data=sample_data,
        location_id=1,
        base_dir=tmp_path,
        synthetic=True
    )

    assert file_path.exists()

    assert file_path.suffix == ".json"

    assert file_path.parent.parent.name == source

    with file_path.open(
        "r",
        encoding="utf-8"
    ) as file:

        stored_data = json.load(file)

    assert stored_data == sample_data

    print(f"\n{source}: Raw storage test passed!")


def test_invalid_source(tmp_path):

    with pytest.raises(ValueError):

        save_raw_data(
            source="invalid_source",
            data={"test": True},
            base_dir=tmp_path,
            synthetic=True
        )


def test_live_storage_disabled(
    tmp_path,
    monkeypatch
):

    monkeypatch.setattr(
        Config,
        "LIVE_COLLECTION_ENABLED",
        False
    )

    with pytest.raises(PermissionError):

        save_raw_data(
            source="traffic_flow",
            data={"test": True},
            base_dir=tmp_path
        )