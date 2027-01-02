import json

from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

from config import Config


BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DATA_DIR = BASE_DIR / "data" / "raw"

ALLOWED_SOURCES = {
    "traffic_flow",
    "traffic_incidents",
    "weather"
}


def save_raw_data(
    source,
    data,
    location_id=None,
    base_dir=None,
    synthetic=False
):

    if source not in ALLOWED_SOURCES:
        raise ValueError("Invalid data source.")

    if not isinstance(data, dict):
        raise ValueError("Raw data must be a dictionary.")

    if not synthetic and not Config.LIVE_COLLECTION_ENABLED:
        raise PermissionError(
            "Live API data storage is disabled."
        )

    if location_id is not None:
        location_id = int(location_id)

        if location_id <= 0:
            raise ValueError("Invalid location ID.")

    if synthetic and base_dir is None:
        raise ValueError(
            "Synthetic data requires a separate test directory."
        )

    root = (
        Path(base_dir)
        if base_dir is not None
        else RAW_DATA_DIR
    )

    now = datetime.now(timezone.utc)

    date_folder = now.strftime("%Y-%m-%d")

    timestamp = now.strftime(
        "%Y%m%dT%H%M%S_%fZ"
    )

    folder = root / source / date_folder

    folder.mkdir(
        parents=True,
        exist_ok=True
    )

    unique_id = uuid4().hex[:8]

    if location_id is not None:

        filename = (
            f"{source}_{location_id}_"
            f"{timestamp}_{unique_id}.json"
        )

    else:

        filename = (
            f"{source}_{timestamp}_{unique_id}.json"
        )

    file_path = folder / filename

    temporary_path = file_path.with_suffix(".tmp")

    try:

        with temporary_path.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False,
                allow_nan=False
            )

        temporary_path.replace(file_path)

    finally:

        if temporary_path.exists():
            temporary_path.unlink()

    return file_path