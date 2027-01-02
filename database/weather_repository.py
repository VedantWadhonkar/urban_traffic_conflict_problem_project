from database.connection import get_db_connection
from database.traffic_repository import to_mysql_datetime


def save_weather_data(data):

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO weather_data (
                city,
                collected_at,
                weather_time,
                latitude,
                longitude,
                temperature,
                humidity,
                precipitation,
                rainfall,
                weather_code,
                weather_condition,
                cloud_cover,
                wind_speed,
                wind_gusts,
                surface_pressure,
                visibility_meters,
                visibility_km,
                visibility_time
            )
            VALUES (
                %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s
            )
        """

        values = (
            data["city"],
            to_mysql_datetime(data["collected_at"]),
            to_mysql_datetime(data["weather_time"]),
            data["latitude"],
            data["longitude"],
            data["temperature"],
            data["humidity"],
            data["precipitation"],
            data["rainfall"],
            data["weather_code"],
            data["weather_condition"],
            data["cloud_cover"],
            data["wind_speed"],
            data["wind_gusts"],
            data["surface_pressure"],
            data["visibility_meters"],
            data["visibility_km"],
            to_mysql_datetime(data["visibility_time"])
            if data.get("visibility_time") else None
        )

        cursor.execute(query, values)

        weather_id = cursor.lastrowid

        connection.commit()

        return weather_id

    except Exception:

        if connection is not None:
            connection.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()