
def validate_data(drivers, trucks, orders):
    """Validate the initial fleet and order datasets."""

    issues = []

    # Check duplicate order IDs
    duplicate_orders = orders[
        orders["order_id"].duplicated(keep=False)
    ]

    for order_id in duplicate_orders["order_id"].unique():
        issues.append(
            f"Duplicate order ID: {order_id}"
        )

    # Check invalid order weight
    invalid_weight = orders[orders["weight_kg"] <= 0]

    for _, order in invalid_weight.iterrows():
        issues.append(
            f"Invalid weight for order {order['order_id']}"
        )

    # Check invalid order volume
    invalid_volume = orders[orders["volume_m3"] <= 0]

    for _, order in invalid_volume.iterrows():
        issues.append(
            f"Invalid volume for order {order['order_id']}"
        )

    # Check invalid truck capacity
    invalid_trucks = trucks[
        (trucks["capacity_kg"] <= 0) |
        (trucks["capacity_m3"] <= 0)
    ]

    for _, truck in invalid_trucks.iterrows():
        issues.append(
            f"Invalid capacity for truck {truck['truck_id']}"
        )

    # Check invalid driver hours
    invalid_drivers = drivers[
        (drivers["hours_driven_today"] < 0) |
        (drivers["hours_driven_today"] > 9)
    ]

    for _, driver in invalid_drivers.iterrows():
        issues.append(
            f"Invalid driving hours for driver {driver['driver_id']}"
        )

    return issues


if __name__ == "__main__":
    from app.data_loader import load_data

    drivers, trucks, orders = load_data()

    issues = validate_data(drivers, trucks, orders)

    if issues:
        print("DATA VALIDATION ISSUES:")
        for issue in issues:
            print("-", issue)
    else:
        print("All data is valid!")



    # Valid depot codes
    valid_depots = {"DEL", "BOM", "BLR", "HYD"}

    for _, driver in drivers.iterrows():
        if driver["depot"] not in valid_depots:
            issues.append(
                f"Invalid depot for driver {driver['driver_id']}"
            )

    for _, truck in trucks.iterrows():
        if truck["depot"] not in valid_depots:
            issues.append(
                f"Invalid depot for truck {truck['truck_id']}"
            )

    # Valid licence classes
    valid_licences = {"LMV", "HMV"}

    for _, driver in drivers.iterrows():
        if driver["licence_class"] not in valid_licences:
            issues.append(
                f"Invalid licence for driver {driver['driver_id']}"
            )

    # Valid order priorities
    valid_priorities = {"express", "standard"}

    for _, order in orders.iterrows():
        if order["priority"] not in valid_priorities:
            issues.append(
                f"Invalid priority for order {order['order_id']}"
            )

    # Validate geographic coordinates
    coordinate_columns = [
        "pickup_lat", "drop_lat"
    ]

    longitude_columns = [
        "pickup_lon", "drop_lon"
    ]

    for _, order in orders.iterrows():
        for column in coordinate_columns:
            if not -90 <= order[column] <= 90:
                issues.append(
                    f"Invalid latitude for order {order['order_id']}"
                )

        for column in longitude_columns:
            if not -180 <= order[column] <= 180:
                issues.append(
                    f"Invalid longitude for order {order['order_id']}"
                )

    # Check missing values
    for name, dataframe in [
        ("drivers", drivers),
        ("trucks", trucks),
        ("orders", orders)
    ]:
        if dataframe.isnull().any().any():
            issues.append(
                f"Missing values found in {name} dataset"
            )
