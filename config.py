import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


class Config:

    # TomTom API configuration
    TOMTOM_API_KEY = os.getenv("TOMTOM_API_KEY")

    TOMTOM_BASE_URL = os.getenv(
        "TOMTOM_BASE_URL",
        "https://api.tomtom.com"
    )

    # City configuration
    CITY_NAME = os.getenv("CITY_NAME", "Pune")

    CITY_LATITUDE = float(
        os.getenv("CITY_LATITUDE", "18.5204")
    )

    CITY_LONGITUDE = float(
        os.getenv("CITY_LONGITUDE", "73.8567")
    )

    # Data collection configuration
    COLLECTION_INTERVAL_MINUTES = int(
        os.getenv("COLLECTION_INTERVAL_MINUTES", "15")
    )

    REQUEST_TIMEOUT_SECONDS = int(
        os.getenv("REQUEST_TIMEOUT_SECONDS", "30")
    )

    PUNE_BOUNDING_BOX = os.getenv(
        "PUNE_BOUNDING_BOX",
        "73.70,18.40,74.05,18.70"
    )

    @classmethod
    def validate(cls):
        if not cls.TOMTOM_API_KEY:
            raise ValueError(
                "TomTom API key is missing."
            )

        return True