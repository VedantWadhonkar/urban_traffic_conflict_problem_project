from datetime import datetime, timezone

from database.connection import get_db_connection
from database.traffic_repository import save_traffic_flow


def test_traffic_storage():

    sample_data = {
        "collected_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "road_class": "FRC3",
        "current_speed": 25,
        "free_flow_speed": 50,
        "current_travel_time": 720,
        "free_flow_travel_time": 360,
        "confidence": 0.95,
        "road_closure": False,
        "congestion_percentage": 50,
        "delay_seconds": 360,
        "congestion_level": "High"
    }

    flow_id = save_traffic_flow(1, sample_data)

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT location_id,
                   current_speed,
                   congestion_percentage,
                   congestion_level
            FROM traffic_flow
            WHERE flow_id = %s
            """,
            (flow_id,)
        )

        record = cursor.fetchone()

        assert record is not None
        assert record[0] == 1
        assert float(record[1]) == 25
        assert float(record[2]) == 50
        assert record[3] == "High"

        print("\nTraffic storage test successful!")
        print(f"Flow ID: {flow_id}")
        print(f"Stored record: {record}")

    finally:

        # Remove synthetic test data
        cursor.execute(
            "DELETE FROM traffic_flow WHERE flow_id = %s",
            (flow_id,)
        )

        connection.commit()

        cursor.close()
        connection.close()

        print("Synthetic test record removed.")