
import math


EARTH_RADIUS_KM = 6371

DEPOT_COORDINATES = {
    "DEL": (28.6139, 77.2090),
    "BOM": (19.0760, 72.8777),
    "BLR": (12.9716, 77.5946),
    "HYD": (17.3850, 78.4867)
}

AVERAGE_SPEED_KMH = 40
HANDLING_HOURS = 0.5
MAX_DAILY_DRIVING_HOURS = 9


def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate straight-line distance using the Haversine formula."""

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    latitude_difference = lat2 - lat1
    longitude_difference = lon2 - lon1

    a = (
        math.sin(latitude_difference / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(longitude_difference / 2) ** 2
    )

    a = max(0.0, min(1.0, a))

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return round(EARTH_RADIUS_KM * c, 2)


def get_depot_pickup_distance(depot, pickup_lat, pickup_lon):
    """Calculate distance from depot to pickup location."""

    if depot not in DEPOT_COORDINATES:
        raise ValueError(f"Unknown depot: {depot}")

    depot_lat, depot_lon = DEPOT_COORDINATES[depot]

    return calculate_distance(
        depot_lat,
        depot_lon,
        pickup_lat,
        pickup_lon
    )


def is_pickup_within_depot_limit(depot, pickup_lat, pickup_lon):
    """Check whether pickup is within 100 km of depot."""

    distance = get_depot_pickup_distance(
        depot,
        pickup_lat,
        pickup_lon
    )

    return distance <= 100


def calculate_trip_hours(depot_pickup_distance, pickup_drop_distance):
    """Calculate estimated driving and handling hours."""

    total_distance = depot_pickup_distance + pickup_drop_distance
    driving_hours = total_distance / AVERAGE_SPEED_KMH

    return round(driving_hours + HANDLING_HOURS, 2)


def can_driver_complete_trip(hours_driven_today, estimated_trip_hours):
    """Check whether driver stays within the 9-hour daily limit."""

    return (
        hours_driven_today + estimated_trip_hours
        <= MAX_DAILY_DRIVING_HOURS
    )


def is_truck_compatible(truck, order):
    """Check whether a truck can handle an order."""

    if truck["status"] != "available":
        return False

    if truck["capacity_kg"] < order["weight_kg"]:
        return False

    if truck["capacity_m3"] < order["volume_m3"]:
        return False

    if order["temp_controlled"] and not truck["refrigerated"]:
        return False

    if order["hazmat"] and not truck["hazmat_approved"]:
        return False

    return True


def is_driver_compatible(driver, truck, order, estimated_trip_hours):
    """Check whether driver is eligible for truck and order."""

    if not driver["on_duty"]:
        return False

    if driver["depot"] != truck["depot"]:
        return False

    if order["hazmat"] and not driver["hazmat_certified"]:
        return False

    if truck["gvw_kg"] > 7500 and driver["licence_class"] != "HMV":
        return False

    if not can_driver_complete_trip(
        driver["hours_driven_today"],
        estimated_trip_hours
    ):
        return False

    return True


def find_best_assignment(order, drivers, trucks):
    """Find the best compatible driver and truck for an order."""

    best_assignment = None
    best_score = None

    for _, truck in trucks.iterrows():

        truck = truck.to_dict()

        if not is_truck_compatible(truck, order):
            continue

        depot = truck["depot"]

        depot_pickup_distance = get_depot_pickup_distance(
            depot,
            order["pickup_lat"],
            order["pickup_lon"]
        )

        if depot_pickup_distance > 100:
            continue

        pickup_drop_distance = calculate_distance(
            order["pickup_lat"],
            order["pickup_lon"],
            order["drop_lat"],
            order["drop_lon"]
        )

        estimated_trip_hours = calculate_trip_hours(
            depot_pickup_distance,
            pickup_drop_distance
        )

        for _, driver in drivers.iterrows():

            driver = driver.to_dict()

            if not is_driver_compatible(
                driver,
                truck,
                order,
                estimated_trip_hours
            ):
                continue

            truck_efficiency = (
                truck["capacity_kg"],
                truck["capacity_m3"]
            )

            specialist_penalty = (
                int(
                    driver["hazmat_certified"]
                    and not order["hazmat"]
                )
                + int(
                    driver["licence_class"] == "HMV"
                    and truck["gvw_kg"] <= 7500
                )
            )

            if order["priority"] == "express":
                score = (
                    -driver["rating"],
                    *truck_efficiency,
                    specialist_penalty,
                    estimated_trip_hours
                )
            else:
                score = (
                    *truck_efficiency,
                    specialist_penalty,
                    -driver["rating"],
                    estimated_trip_hours
                )

            if best_score is None or score < best_score:
                best_score = score

                best_assignment = {
                    "driver_id": driver["driver_id"],
                    "driver_name": driver["name"],
                    "truck_id": truck["truck_id"],
                    "depot": depot,
                    "depot_pickup_distance_km": depot_pickup_distance,
                    "pickup_drop_distance_km": pickup_drop_distance,
                    "estimated_trip_hours": estimated_trip_hours,
                    "driver_rating": driver["rating"],
                    "reason": (
                        "Selected based on express priority, "
                        "driver rating and efficient truck selection."
                        if order["priority"] == "express"
                        else
                        "Selected based on efficient truck selection "
                        "and driver eligibility."
                    )
                }

    return best_assignment
