import pytest

from database.connection import get_db_connection
from database.log_repository import save_collection_log


@pytest.mark.parametrize(
    "status, records, error",
    [
        ("SUCCESS", 1, None),
        ("FAILED", 0, "Synthetic timeout"),
        ("PARTIAL", 5, "Synthetic partial failure"),
        ("SKIPPED", 0, None)
    ]
)
def test_collection_log(status, records, error):

    log_id = save_collection_log(
        api_name="TEST_API",
        status=status,
        records_collected=records,
        location_id=1,
        response_time_ms=250,
        error_message=error
    )

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT api_name,
                   status,
                   records_collected,
                   response_time_ms,
                   error_message
            FROM collection_logs
            WHERE log_id = %s
            """,
            (log_id,)
        )

        record = cursor.fetchone()

        assert record is not None

        assert record[0] == "TEST_API"
        assert record[1] == status
        assert record[2] == records
        assert record[3] == 250
        assert record[4] == error

        print(f"\n{status}: Logging test passed!")

    finally:

        cursor.execute(
            """
            DELETE FROM collection_logs
            WHERE log_id = %s
            """,
            (log_id,)
        )

        connection.commit()

        cursor.close()
        connection.close()

        print("Synthetic log removed.")


def test_invalid_status():

    with pytest.raises(ValueError):

        save_collection_log(
            api_name="TEST_API",
            status="INVALID"
        )


def test_invalid_record_count():

    with pytest.raises(ValueError):

        save_collection_log(
            api_name="TEST_API",
            status="SUCCESS",
            records_collected=-1
        )