from datetime import datetime, timezone, timedelta

from config import Config

from collector.quota_storage import (
    get_quota_connection,
    initialize_quota_storage
)


def get_api_limits(api_name):

    limits = {
        "traffic_flow": (
            Config.TRAFFIC_FLOW_DAILY_LIMIT,
            Config.TRAFFIC_FLOW_MONTHLY_LIMIT
        ),
        "traffic_incidents": (
            Config.TRAFFIC_INCIDENT_DAILY_LIMIT,
            Config.TRAFFIC_INCIDENT_MONTHLY_LIMIT
        ),
        "weather": (
            Config.WEATHER_DAILY_LIMIT,
            Config.WEATHER_MONTHLY_LIMIT
        )
    }

    if api_name not in limits:
        raise ValueError("Unknown API name.")

    return limits[api_name]


def reserve_request(api_name, db_path=None):

    daily_limit, monthly_limit = get_api_limits(
        api_name
    )

    if not Config.API_QUOTA_ENABLED:
        return True

    now = datetime.now(timezone.utc)

    today = now.strftime("%Y-%m-%d")
    month = now.strftime("%Y-%m")

    initialize_quota_storage(db_path)

    connection = get_quota_connection(db_path)

    try:

        # Prevent concurrent quota updates
        connection.execute("BEGIN IMMEDIATE")

        cooldown = connection.execute(
            """
            SELECT blocked_until
            FROM api_cooldowns
            WHERE api_name = ?
            """,
            (api_name,)
        ).fetchone()

        if cooldown:

            blocked_until = datetime.fromisoformat(
                cooldown[0]
            )

            if now < blocked_until:
                connection.rollback()
                return False

        daily_count = connection.execute(
            """
            SELECT COALESCE(SUM(request_count), 0)
            FROM api_usage
            WHERE api_name = ?
              AND usage_date = ?
            """,
            (api_name, today)
        ).fetchone()[0]

        monthly_count = connection.execute(
            """
            SELECT COALESCE(SUM(request_count), 0)
            FROM api_usage
            WHERE api_name = ?
              AND usage_date LIKE ?
            """,
            (api_name, month + "%")
        ).fetchone()[0]

        if (
            daily_count >= daily_limit
            or monthly_count >= monthly_limit
        ):

            connection.rollback()
            return False

        connection.execute(
            """
            INSERT INTO api_usage (
                api_name,
                usage_date,
                request_count
            )
            VALUES (?, ?, 1)

            ON CONFLICT(api_name, usage_date)
            DO UPDATE SET
                request_count = request_count + 1
            """,
            (api_name, today)
        )

        connection.commit()

        return True

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()

def activate_cooldown(api_name, seconds=900, db_path=None):

    get_api_limits(api_name)

    if seconds <= 0:
        raise ValueError(
            "Cooldown duration must be positive."
        )

    initialize_quota_storage(db_path)

    blocked_until = (
        datetime.now(timezone.utc)
        + timedelta(seconds=seconds)
    ).isoformat()

    connection = get_quota_connection(db_path)

    try:

        connection.execute("BEGIN IMMEDIATE")

        connection.execute(
            """
            INSERT INTO api_cooldowns (
                api_name,
                blocked_until
            )
            VALUES (?, ?)

            ON CONFLICT(api_name)
            DO UPDATE SET blocked_until = MAX(
                api_cooldowns.blocked_until,
                excluded.blocked_until
            )
            """,
            (api_name, blocked_until)
        )

        connection.commit()

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()

    return blocked_until

def get_usage(api_name, db_path=None):

    daily_limit, monthly_limit = get_api_limits(
        api_name
    )

    now = datetime.now(timezone.utc)

    today = now.strftime("%Y-%m-%d")
    month = now.strftime("%Y-%m")

    initialize_quota_storage(db_path)

    connection = get_quota_connection(db_path)

    try:

        daily_count = connection.execute(
            """
            SELECT COALESCE(SUM(request_count), 0)
            FROM api_usage
            WHERE api_name = ?
              AND usage_date = ?
            """,
            (api_name, today)
        ).fetchone()[0]

        monthly_count = connection.execute(
            """
            SELECT COALESCE(SUM(request_count), 0)
            FROM api_usage
            WHERE api_name = ?
              AND usage_date LIKE ?
            """,
            (api_name, month + "%")
        ).fetchone()[0]

        return {
            "api_name": api_name,
            "daily_used": daily_count,
            "daily_limit": daily_limit,
            "daily_remaining": max(
                0, daily_limit - daily_count
            ),
            "monthly_used": monthly_count,
            "monthly_limit": monthly_limit,
            "monthly_remaining": max(
                0, monthly_limit - monthly_count
            )
        }

    finally:

        connection.close()


if __name__ == "__main__":

    print("=" * 50)
    print("API QUOTA USAGE REPORT")
    print("=" * 50)

    for api in [
        "traffic_flow",
        "traffic_incidents",
        "weather"
    ]:

        usage = get_usage(api)

        print(f"\nAPI: {api}")

        print(
            f"Daily Usage: "
            f"{usage['daily_used']}/"
            f"{usage['daily_limit']}"
        )

        print(
            f"Monthly Usage: "
            f"{usage['monthly_used']}/"
            f"{usage['monthly_limit']}"
        )

        print(
            "Daily Remaining:",
            usage["daily_remaining"]
        )

        print(
            "Monthly Remaining:",
            usage["monthly_remaining"]
        )