import mysql.connector

from mysql.connector import Error
from config import Config


def get_db_connection():

    if not Config.DB_PASSWORD:
        raise ValueError("Database password is missing.")

    connection = mysql.connector.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        database=Config.DB_NAME,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        connection_timeout=10,
        charset="utf8mb4",
        autocommit=False,
        time_zone="+00:00"
    )

    return connection


def test_connection():

    connection = None
    cursor = None

    try:

        connection = get_db_connection()

        if connection.is_connected():

            print("Database connected successfully!")

            cursor = connection.cursor()

            cursor.execute(
                "SELECT VERSION(), DATABASE(), CURRENT_USER()"
            )

            version, database, user = cursor.fetchone()

            print(f"MySQL Version: {version}")
            print(f"Database: {database}")
            print(f"Connected User: {user}")

            cursor.execute("SHOW TABLES")

            tables = cursor.fetchall()

            print(f"\nTotal Tables: {len(tables)}")

            print("\nAvailable Tables:")

            for table in tables:
                print(f"- {table[0]}")

    except (Error, ValueError) as error:

        print(f"Database connection failed: {error}")

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            if connection.is_connected():
                connection.close()

                print("\nDatabase connection closed.")


if __name__ == "__main__":

    test_connection()