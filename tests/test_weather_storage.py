from datetime import datetime, timezone

from database.connection import get_db_connection
from database.weather_repository import save_weather_data


def test_weather_storage():

    timestamp = datetime.now(timezone.utc).isoformat()

    sample_data = {
        "city": "Pune",
        "collected_at": timestamp,
        "weather_time": timestamp,
        "latitude": 18.5204,
        "longitude": 73.8567,
        "temperature": 25.5,
        "humidity": 60,
        "precipitation": 2.5,
        "rainfall": 2.5,
        "weather_code": 61,
        "weather_condition": "Rain",
        "cloud_cover": 80,
        "wind_speed": 12.5,
        "wind_gusts": 20.5,
        "surface_pressure": 954.5,
        "visibility_meters": 8000,
        "visibility_km": 8.0,
        "visibility_time": timestamp
    }

    weather_id = save_weather_data(sample_data)

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT city,
                   temperature,
                   humidity,
                   weather_condition,
                   visibility_km
            FROM weather_data
            WHERE weather_id = %s
            """,
            (weather_id,)
        )

        record = cursor.fetchone()

        assert record is not None
        assert record[0] == "Pune"
        assert float(record[1]) == 25.5
        assert float(record[2]) == 60
        assert record[3] == "Rain"
        assert float(record[4]) == 8.0

        print("\nWeather storage test successful!")
        print(f"Weather ID: {weather_id}")
        print(f"Stored record: {record}")

    finally:

        cursor.execute(
            "DELETE FROM weather_data WHERE weather_id = %s",
            (weather_id,)
        )

        connection.commit()

        cursor.close()
        connection.close()

        print("Synthetic weather record removed.")