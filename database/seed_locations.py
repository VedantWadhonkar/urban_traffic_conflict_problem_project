from mysql.connector import Error

from database.connection import get_db_connection
from collector.location_loader import load_locations


def seed_locations():

    connection = None
    cursor = None

    try:

        locations = load_locations(active_only=False)

        connection = get_db_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO locations (
                location_id,
                location_name,
                latitude,
                longitude,
                category,
                city,
                is_active
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s) AS new
            ON DUPLICATE KEY UPDATE
                location_name = new.location_name,
                latitude = new.latitude,
                longitude = new.longitude,
                category = new.category,
                city = new.city,
                is_active = new.is_active
        """

        records = [
            (
                location["location_id"],
                location["location_name"],
                location["latitude"],
                location["longitude"],
                location["category"],
                location["city"],
                location["is_active"]
            )
            for location in locations
        ]

        cursor.executemany(query, records)

        connection.commit()

        print("Locations synchronized successfully!")
        print(f"CSV records processed: {len(records)}")

        cursor.execute("SELECT COUNT(*) FROM locations")

        total = cursor.fetchone()[0]

        print(f"Total database locations: {total}")

        cursor.execute("""
            SELECT location_id, location_name, city
            FROM locations
            ORDER BY location_id
        """)

        print("\nStored Locations:")

        for row in cursor.fetchall():
            print(f"{row[0]}. {row[1]} | {row[2]}")

    except (Error, ValueError, FileNotFoundError) as error:

        if connection is not None:
            connection.rollback()

        print(f"Location insertion failed: {error}")

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


if __name__ == "__main__":

    seed_locations()