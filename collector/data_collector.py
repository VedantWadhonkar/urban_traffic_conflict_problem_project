import json

from api.traffic_flow import fetch_traffic_flow
from config import Config


def process_traffic_data(result):

    traffic = result["traffic_data"]

    current_speed = traffic["currentSpeed"]
    free_flow_speed = traffic["freeFlowSpeed"]

    current_time = traffic["currentTravelTime"]
    free_flow_time = traffic["freeFlowTravelTime"]

    # Calculate congestion percentage
    congestion = None

    if free_flow_speed > 0:
        congestion = max(
            0,
            (1 - current_speed / free_flow_speed) * 100
        )

    # Calculate additional travel delay
    delay = max(0, current_time - free_flow_time)

    # Classify traffic conditions
    if traffic["roadClosure"]:
        level = "Closed"
    elif congestion is None:
        level = "Unknown"
    elif congestion >= 75:
        level = "Severe"
    elif congestion >= 50:
        level = "High"
    elif congestion >= 25:
        level = "Moderate"
    else:
        level = "Normal"

    return {
        "city": Config.CITY_NAME,
        "collected_at": result["collected_at"],
        "latitude": result["latitude"],
        "longitude": result["longitude"],
        "road_class": traffic["frc"],
        "current_speed": current_speed,
        "free_flow_speed": free_flow_speed,
        "current_travel_time": current_time,
        "free_flow_travel_time": free_flow_time,
        "confidence": traffic["confidence"],
        "road_closure": traffic["roadClosure"],
        "congestion_percentage": (
            round(congestion, 2)
            if congestion is not None else None
        ),
        "delay_seconds": delay,
        "congestion_level": level
    }


if __name__ == "__main__":

    result = fetch_traffic_flow(
        Config.CITY_LATITUDE,
        Config.CITY_LONGITUDE
    )

    if result is not None:

        processed_data = process_traffic_data(result)

        print("Traffic data processed successfully!")

        print(json.dumps(processed_data, indent=4))

    else:
        print("Data collection failed.")