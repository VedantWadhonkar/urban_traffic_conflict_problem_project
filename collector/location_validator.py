import time

from api.traffic_flow import fetch_traffic_flow
from collector.location_loader import load_locations


def validate_locations():

    locations = load_locations()

    successful = 0
    failed = 0
    review = 0

    print("Starting traffic location validation...\n")

    for location in locations:

        location_id = location["location_id"]
        name = location["location_name"]
        latitude = location["latitude"]
        longitude = location["longitude"]

        print(f"Checking {location_id}. {name}")

        try:

            result = fetch_traffic_flow(
                latitude,
                longitude
            )

            if not result:
                failed += 1
                print("Status: FAILED\n")
                continue

            traffic = result["traffic_data"]

            current_speed = traffic.get("currentSpeed")
            free_flow_speed = traffic.get("freeFlowSpeed")
            confidence = traffic.get("confidence")
            road_class = traffic.get("frc")

            print(f"Road Class: {road_class}")
            print(f"Current Speed: {current_speed} km/h")
            print(f"Free Flow Speed: {free_flow_speed} km/h")
            print(f"Confidence: {confidence}")

            if (
                current_speed is not None
                and current_speed >= 0
                and free_flow_speed is not None
                and free_flow_speed > 0
                and confidence is not None
                and confidence >= 0.7
            ):

                successful += 1
                print("Status: PASSED\n")

            else:

                review += 1
                print("Status: NEEDS REVIEW\n")

        except Exception as error:

            failed += 1

            print(f"Error Type: {type(error).__name__}")
            print("Status: FAILED\n")

        finally:

            time.sleep(1)

    print("=" * 45)
    print("LOCATION VALIDATION SUMMARY")
    print("=" * 45)

    print(f"Total Locations: {len(locations)}")
    print(f"Passed: {successful}")
    print(f"Needs Review: {review}")
    print(f"Failed: {failed}")


if __name__ == "__main__":

    validate_locations()