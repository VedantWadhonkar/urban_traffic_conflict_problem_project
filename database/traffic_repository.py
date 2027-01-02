from datetime import datetime, timezone

from database.connection import get_db_connection


def to_mysql_datetime(value):

    if isinstance(value, str):
        value = datetime.fromisoformat(value)

    if value.tzinfo is None:
        raise ValueError("Timestamp must include timezone.")

    return value.astimezone(
        timezone.utc
    ).replace(tzinfo=None)


def save_traffic_flow(location_id, data):

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO traffic_flow (
                location_id,
                collected_at,
                road_class,
                current_speed,
                free_flow_speed,
                current_travel_time,
                free_flow_travel_time,
                confidence,
                road_closure,
                congestion_percentage,
                delay_seconds,
                congestion_level
            )
            VALUES (
                %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s
            )
        """

        values = (
            location_id,
            to_mysql_datetime(data["collected_at"]),
            data["road_class"],
            data["current_speed"],
            data["free_flow_speed"],
            data["current_travel_time"],
            data["free_flow_travel_time"],
            data["confidence"],
            data["road_closure"],
            data["congestion_percentage"],
            data["delay_seconds"],
            data["congestion_level"]
        )

        cursor.execute(query, values)

        flow_id = cursor.lastrowid

        connection.commit()

        return flow_id

    except Exception:

        if connection is not None:
            connection.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()