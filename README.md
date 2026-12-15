# Order Routing API

A Python-based order routing system built with FastAPI that automatically finds the most suitable driver and truck for a delivery order based on vehicle capacity, driver eligibility, depot distance, and estimated trip duration.

## Features

- **Automatic Assignment:** Finds a compatible driver and truck for each order.
- **Truck Compatibility:** Checks weight capacity, volume capacity, refrigeration, hazardous material approval, and availability.
- **Driver Compatibility:** Validates duty status, depot matching, licence class, and hazardous material certification.
- **Distance Calculation:** Uses the Haversine formula to calculate geographical distances.
- **Depot Validation:** Ensures pickup locations are within 100 km of the assigned depot.
- **Working Hours Validation:** Checks whether a driver can complete the estimated trip within the 9-hour daily driving limit.
- **Best Assignment Selection:** Prioritizes shorter estimated trip durations and higher driver ratings.
- **REST API:** Provides endpoints using FastAPI.

## Tech Stack

- Python
- FastAPI
- Pandas
- Pydantic
- Uvicorn

## Project Structure

```text
order-routing-api/
│
├── app/
│   ├── main.py
│   ├── routing.py
│   ├── schemas.py
│   ├── data_loader.py
│   └── data_validator.py
│
├── data/
│   ├── drivers.csv
│   ├── trucks.csv
│   └── orders.csv
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Anilreddy7979/order-routing-api.git
cd order-routing-api
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
venv\Scripts\Activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

## API Documentation

FastAPI Swagger UI:

`http://127.0.0.1:8000/docs`

### Available Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API health |
| GET | `/drivers` | Retrieve driver data |
| GET | `/trucks` | Retrieve truck data |
| POST | `/orders/route` | Find the best driver and truck for an order |

## Sample API Request

**POST** `/orders/route`

```json
{
  "order_id": "TEST001",
  "customer": "Test Customer",
  "pickup_lat": 19.0760,
  "pickup_lon": 72.8777,
  "drop_lat": 19.1000,
  "drop_lon": 72.9000,
  "weight_kg": 500,
  "volume_m3": 2,
  "temp_controlled": false,
  "hazmat": false,
  "priority": "standard"
}
```

## Sample Successful Response

```json
{
  "status": "assigned",
  "message": "Order assigned successfully",
  "order_id": "TEST001",
  "assignment": {
    "driver_id": "D022",
    "driver_name": "Pradeep Naik",
    "truck_id": "T009",
    "depot": "BOM",
    "depot_pickup_distance_km": 0,
    "pickup_drop_distance_km": 3.55,
    "estimated_trip_hours": 0.59,
    "driver_rating": 4.8
  }
}
```

## No Compatible Assignment

If no compatible driver and truck are available, the API returns:

```json
{
  "status": "unassigned",
  "message": "No compatible driver and truck found",
  "order_id": "TEST001"
}
```

## Assignment Logic

The system follows these steps:

1. Validate truck availability and order requirements.
2. Check whether the pickup location is within the depot distance limit.
3. Calculate pickup-to-drop distance.
4. Estimate trip duration using an average speed of 40 km/h and 30 minutes of handling time.
5. Validate driver eligibility and remaining working hours.
6. Select the assignment with the shortest estimated trip duration. If tied, prefer the driver with the higher rating.

## Running Data Validation

```bash
python -m app.data_validator
```

## Author

**Anil Reddy**

GitHub: [Anilreddy7979](https://github.com/Anilreddy7979)

---

Built as a Python backend project demonstrating REST API development, data validation, geographical distance calculation, and automated delivery resource allocation.