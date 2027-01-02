from datetime import datetime, timezone
from uuid import uuid4

from database.connection import get_db_connection
from database.incident_repository import save_traffic_incidents


def test_incident_storage():

    test_id = f"TEST-{uuid4().hex}"

    sample_data = {
        "city": "Pune",
        "collected_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "incidents": [
            {
                "geometry": {
                    "type": "LineString",
                    "coordinates": [
                        [73.8475, 18.5308],
                        [73.8480, 18.5310]
                    ]
                },

                "properties": {
                    "id": test_id,
                    "iconCategory": 6,
                    "magnitudeOfDelay": 2,

                    "events": [
                        {
                            "description": "Stationary traffic"
                        }
                    ],

                    "startTime": None,
                    "endTime": None,
                    "from": "Test Road A",
                    "to": "Test Road B",
                    "length": 500,
                    "delay": 180,
                    "roadNumbers": ["TEST-ROAD"],
                    "timeValidity": "present"
                }
            }
        ]
    }

    inserted = save_traffic_incidents(sample_data)

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        assert inserted == 1

        cursor.execute(
            """
            SELECT incident_id,
                   city,
                   description,
                   delay_seconds
            FROM traffic_incidents
            WHERE incident_id = %s
            """,
            (test_id,)
        )

        record = cursor.fetchone()

        assert record is not None
        assert record[0] == test_id
        assert record[1] == "Pune"
        assert record[2] == "Stationary traffic"
        assert record[3] == 180

        print("\nIncident storage test successful!")
        print(f"Stored record: {record}")

    finally:

        cursor.execute(
            """
            DELETE FROM traffic_incidents
            WHERE incident_id = %s
            """,
            (test_id,)
        )

        connection.commit()

        cursor.close()
        connection.close()

        print("Synthetic incident record removed.")