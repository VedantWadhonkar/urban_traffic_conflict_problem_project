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

    WEATHER_API_URL = os.getenv(
        "WEATHER_API_URL",
        "https://api.open-meteo.com/v1/forecast"
    )

    DB_HOST = os.getenv("DB_HOST", "localhost")

    DB_PORT = int(os.getenv("DB_PORT", "3306"))

    DB_NAME = os.getenv(
        "DB_NAME", "urban_traffic_db"
    )

    DB_USER = os.getenv(
        "DB_USER", "urban_traffic_user"
    )
    TRAFFIC_FLOW_INTERVAL_MINUTES = int(
        os.getenv("TRAFFIC_FLOW_INTERVAL_MINUTES", "60")
    )

    TRAFFIC_INCIDENT_INTERVAL_MINUTES = int(
        os.getenv("TRAFFIC_INCIDENT_INTERVAL_MINUTES", "30")
    )

    WEATHER_INTERVAL_MINUTES = int(
        os.getenv("WEATHER_INTERVAL_MINUTES", "15")
    )

    API_REQUEST_DELAY_SECONDS = float(
        os.getenv("API_REQUEST_DELAY_SECONDS", "1")
    )

    MAX_RETRIES = int(
        os.getenv("MAX_RETRIES", "2")
    )

    RETRY_DELAY_SECONDS = int(
        os.getenv("RETRY_DELAY_SECONDS", "5")
    )

    LIVE_COLLECTION_ENABLED = (
        os.getenv("LIVE_COLLECTION_ENABLED", "false")
        .strip().lower() == "true"
    )
        # API quota protection
    API_QUOTA_ENABLED = (
        os.getenv("API_QUOTA_ENABLED", "true")
        .strip().lower() == "true"
    )

    TRAFFIC_FLOW_DAILY_LIMIT = int(
        os.getenv("TRAFFIC_FLOW_DAILY_LIMIT", "600")
    )

    TRAFFIC_INCIDENT_DAILY_LIMIT = int(
        os.getenv("TRAFFIC_INCIDENT_DAILY_LIMIT", "60")
    )

    WEATHER_DAILY_LIMIT = int(
        os.getenv("WEATHER_DAILY_LIMIT", "120")
    )

    TRAFFIC_FLOW_MONTHLY_LIMIT = int(
        os.getenv("TRAFFIC_FLOW_MONTHLY_LIMIT", "18000")
    )

    TRAFFIC_INCIDENT_MONTHLY_LIMIT = int(
        os.getenv("TRAFFIC_INCIDENT_MONTHLY_LIMIT", "1800")
    )

    WEATHER_MONTHLY_LIMIT = int(
        os.getenv("WEATHER_MONTHLY_LIMIT", "3600")
    )

    DB_PASSWORD = os.getenv("DB_PASSWORD")
    @classmethod
    def validate(cls):
        if not cls.TOMTOM_API_KEY:
            raise ValueError(
                "TomTom API key is missing."
            )

        return True