
import pandas as pd
from pathlib import Path

# Find the project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# CSV file paths
DATA_DIR = BASE_DIR / "data"

DRIVERS_FILE = DATA_DIR / "drivers.csv"
TRUCKS_FILE = DATA_DIR / "trucks.csv"
ORDERS_FILE = DATA_DIR / "orders.csv"


def load_data():
    """Load drivers, trucks, and orders from CSV files."""

    drivers = pd.read_csv(DRIVERS_FILE)
    trucks = pd.read_csv(TRUCKS_FILE)
    orders = pd.read_csv(ORDERS_FILE)

    return drivers, trucks, orders


if __name__ == "__main__":

    drivers, trucks, orders = load_data()

    print("DRIVERS:", len(drivers))
    print("TRUCKS:", len(trucks))
    print("ORDERS:", len(orders))

    print("\nDriver columns:")
    print(drivers.columns.tolist())

    print("\nTruck columns:")
    print(trucks.columns.tolist())

    print("\nOrder columns:")
    print(orders.columns.tolist())

