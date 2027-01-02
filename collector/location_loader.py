import pandas as pd

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

LOCATION_FILE = BASE_DIR / "data" / "locations.csv"


def load_locations(active_only=True):

    if not LOCATION_FILE.exists():
        raise FileNotFoundError(
            "Location CSV file not found."
        )

    df = pd.read_csv(LOCATION_FILE)

    required_columns = [
        "location_id",
        "location_name",
        "latitude",
        "longitude",
        "category",
        "city",
        "is_active"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    if df[required_columns].isnull().any().any():
        raise ValueError(
            "Missing values found in location data."
        )

    if df["location_id"].duplicated().any():
        raise ValueError(
            "Duplicate location IDs found."
        )

    if not df["latitude"].between(-90, 90).all():
        raise ValueError("Invalid latitude values.")

    if not df["longitude"].between(-180, 180).all():
        raise ValueError("Invalid longitude values.")

    if not df["is_active"].isin([0, 1]).all():
        raise ValueError("Invalid active status.")

    if active_only:
        df = df[df["is_active"] == 1]

    return df.to_dict(orient="records")


if __name__ == "__main__":

    locations = load_locations()

    print("Locations loaded successfully!")
    print(f"Total active locations: {len(locations)}")

    print("\nMonitoring Locations:")

    for location in locations:

        print(
            f"{location['location_id']}. "
            f"{location['location_name']} | "
            f"{location['latitude']}, "
            f"{location['longitude']}"
        )