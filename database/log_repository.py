from datetime import datetime, timezone

from database.connection import get_db_connection
from database.traffic_repository import to_mysql_datetime


def save_collection_log(
    api_name,
    status,
    records_collected=0,
    location_id=None,
    response_time_ms=None,
    error_message=None
):

    allowed_statuses = {
        "SUCCESS",
        "FAILED",
        "PARTIAL",
        "SKIPPED"
    }

    if status not in allowed_statuses:
        raise ValueError("Invalid collection status.")

    if records_collected < 0:
        raise ValueError("Invalid record count.")

    if response_time_ms is not None:
        if response_time_ms < 0:
            raise ValueError("Invalid response time.")

    connection = None
    cursor = None

    try:

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO collection_logs (
                api_name,
                location_id,
                collection_time,
                status,
                records_collected,
                response_time_ms,
                error_message
            )
            VALUES (
                %s, %s, %s, %s, %s, %s, %s
            )
        """

        values = (
            api_name,
            location_id,
            to_mysql_datetime(
                datetime.now(timezone.utc)
            ),
            status,
            records_collected,
            response_time_ms,
            error_message
        )

        cursor.execute(query, values)

        log_id = cursor.lastrowid

        connection.commit()

        return log_id

    except Exception:

        if connection is not None:
            connection.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()