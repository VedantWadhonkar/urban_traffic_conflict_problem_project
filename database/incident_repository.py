import json

from database.connection import get_db_connection
from database.traffic_repository import to_mysql_datetime


def optional_datetime(value):

    if value:
        return to_mysql_datetime(value)

    return None


def save_traffic_incidents(result):

    connection = None
    cursor = None

    try:

        incidents = result["incidents"]

        if not incidents:
            return 0

        collected_at = to_mysql_datetime(
            result["collected_at"]
        )

        records = []

        for incident in incidents:

            properties = incident["properties"]

            events = properties.get("events") or []

            description = "; ".join(
                event["description"]
                for event in events
                if event.get("description")
            )

            records.append((
                properties["id"],
                collected_at,
                result["city"],
                properties.get("iconCategory"),
                properties.get("magnitudeOfDelay"),
                description,
                optional_datetime(
                    properties.get("startTime")
                ),
                optional_datetime(
                    properties.get("endTime")
                ),
                properties.get("from"),
                properties.get("to"),
                properties.get("length"),
                properties.get("delay"),
                json.dumps(
                    properties.get("roadNumbers") or []
                ),
                json.dumps(
                    incident.get("geometry")
                ),
                properties.get("timeValidity")
            ))

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO traffic_incidents (
                incident_id,
                collected_at,
                city,
                incident_category,
                magnitude_of_delay,
                description,
                start_time,
                end_time,
                from_location,
                to_location,
                length_meters,
                delay_seconds,
                road_numbers,
                geometry,
                time_validity
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s
            )
        """

        cursor.executemany(query, records)

        connection.commit()

        return len(records)

    except Exception:

        if connection is not None:
            connection.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()