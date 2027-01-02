import sqlite3

from pathlib import Path
from config import BASE_DIR


QUOTA_DB_PATH = (
    BASE_DIR / "data" / "runtime" / "api_quota.db"
)


def get_quota_connection(db_path=None):

    path = Path(
        db_path if db_path is not None
        else QUOTA_DB_PATH
    )

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        str(path),
        timeout=30
    )

    return connection


def initialize_quota_storage(db_path=None):

    connection = get_quota_connection(db_path)

    try:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS api_usage (
                api_name TEXT NOT NULL,
                usage_date TEXT NOT NULL,
                request_count INTEGER NOT NULL
                    DEFAULT 0
                    CHECK (request_count >= 0),

                PRIMARY KEY (
                    api_name,
                    usage_date
                )
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS api_cooldowns (
                api_name TEXT PRIMARY KEY,
                blocked_until TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:

        connection.close()


if __name__ == "__main__":

    initialize_quota_storage()

    print("API quota storage initialized successfully.")
    print(f"Database location: {QUOTA_DB_PATH}")