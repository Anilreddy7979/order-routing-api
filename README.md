# Order Routing API

A Python-based delivery order routing and resource allocation system built with FastAPI. The system automatically assigns compatible drivers and trucks based on order requirements, vehicle capacity, driver eligibility, depot proximity, and delivery priority.

## Features

- **Automatic Assignment:** Finds compatible drivers and trucks for delivery orders.
- **Batch Order Routing:** Processes multiple delivery orders in a single API request.
- **Priority-Based Routing:** Processes express orders before standard orders within a batch.
- **Resource Reservation:** Prevents active assignments from sharing the same driver or truck.
- **Duplicate Order Protection:** Returns the existing assignment when an active order ID is submitted again.
- **Assignment Management:** Supports listing, retrieving, cancelling, and completing active assignments.
- **Automatic Resource Release:** Releases drivers and trucks when assignments are cancelled or completed.
- **Availability Filtering:** Retrieves currently available drivers and trucks.
- **Truck Compatibility:** Checks weight capacity, volume capacity, refrigeration, hazardous material approval, and availability.
- **Driver Compatibility:** Checks duty status, depot matching, licence class, hazardous material certification, and remaining working hours.
- **Specialist Driver Preservation:** Penalizes unnecessary use of specialist drivers during assignment scoring.
- **Distance Calculation:** Uses the Haversine formula to calculate geographical distances.
- **Depot Validation:** Enforces a maximum depot-to-pickup distance of 100 km.
- **Assignment Explanation:** Provides a reason for each successful assignment.
- **Concurrency Protection:** Uses a thread lock to protect assignment operations within a single server process.
- **Data Validation:** Provides a standalone module for validating CSV datasets.
- **Input Validation:** Uses Pydantic to validate incoming order requests.

## Tech Stack

- Python
- FastAPI
- Pandas
- Pydantic
- Uvicorn
- CSV datasets
- Git and GitHub
- Swagger UI
- PowerShell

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
│   ├── orders.csv
│   └── orders_invalid.csv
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
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Validate the dataset

```bash
python -m app.data_validator
```

Expected output:

```text
All data is valid!
```

### 6. Run the application

```bash
uvicorn app.main:app --reload
```

Base URL: http://127.0.0.1:8000

Swagger UI: http://127.0.0.1:8000/docs

ReDoc: http://127.0.0.1:8000/redoc

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API health |
| GET | `/drivers` | Retrieve driver data |
| GET | `/trucks` | Retrieve truck data |
| POST | `/orders/route` | Assign a single order |
| POST | `/orders/route-batch` | Assign multiple orders |
| GET | `/assignments` | List active assignments |
| GET | `/assignments/{order_id}` | Retrieve an active assignment |
| DELETE | `/assignments/{order_id}` | Cancel an assignment and release resources |
| POST | `/assignments/{order_id}/complete` | Complete an assignment and release resources |

## Availability Filtering

Retrieve available drivers:

```text
GET /drivers?available_only=true
```

Retrieve available trucks:

```text
GET /trucks?available_only=true
```

Resources reserved by active assignments are excluded from these filtered results.

## Sample Order Request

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
    "depot_pickup_distance_km": 0.0,
    "pickup_drop_distance_km": 3.55,
    "estimated_trip_hours": 0.59,
    "driver_rating": 4.8,
    "reason": "Selected based on efficient truck selection and driver eligibility."
  }
}
```

Actual assignments depend on resource availability and order requirements.

## No Compatible Assignment

If no compatible unassigned driver and truck are available, the API returns HTTP 200 with the following response:

```json
{
  "status": "unassigned",
  "message": "No compatible unassigned driver and truck found",
  "order_id": "TEST001"
}
```

## Error Handling

| Scenario | HTTP Status | Result |
|---|---|---|
| Successful routing | 200 | Assigned |
| No compatible resources | 200 | Unassigned |
| Invalid order input | 422 | Validation error |
| Invalid batch request format | 422 | Validation error |
| Nonexistent active assignment | 404 | Not found |
| Empty batch request | 200 | Empty results |
| Duplicate active order | 200 | Existing assignment returned |

Example response for a nonexistent assignment:

```json
{
  "detail": "No active assignment found for order NONEXISTENT999"
}
```

## Routing Algorithm

The system follows these steps:

1. Exclude resources reserved by active assignments.
2. Validate truck availability and order requirements.
3. Check the 100 km depot-to-pickup distance limit.
4. Calculate geographical distances using the Haversine formula.
5. Estimate trip duration.
6. Validate driver eligibility and remaining working hours.
7. Rank compatible driver-truck combinations according to order priority.
8. Reserve the selected driver and truck.

### Truck Eligibility

The routing system evaluates:

- Truck availability
- Weight capacity
- Volume capacity
- Refrigeration requirements
- Hazardous material approval
- Depot proximity
- Existing active reservations

### Driver Eligibility

The routing system evaluates:

- Driver duty status
- Depot compatibility
- Required driving licence
- Hazardous material certification
- Remaining working hours
- Existing active reservations

### Routing Parameters

| Parameter | Value |
|---|---|
| Maximum depot pickup distance | 100 km |
| Average travel speed | 40 km/h |
| Handling time | 0.5 hours |
| Daily driver hours limit | 9 hours |

Trip duration is estimated using geographical travel distance, average travel speed, and handling time.

### Standard Order Ranking

Compatible driver-truck combinations are ranked in the following order:

1. Smaller compatible truck weight capacity.
2. Smaller compatible truck volume capacity.
3. Lower specialist driver penalty.
4. Higher driver rating.
5. Shorter estimated trip duration.

This approach prioritizes efficient vehicle selection while preserving specialist drivers where possible.

### Express Order Ranking

Compatible driver-truck combinations are ranked in the following order:

1. Higher driver rating.
2. Smaller compatible truck weight capacity.
3. Smaller compatible truck volume capacity.
4. Lower specialist driver penalty.
5. Shorter estimated trip duration.

Express orders prioritize driver rating while maintaining all mandatory eligibility requirements.

## Batch Order Routing

**POST** `/orders/route-batch`

The batch routing endpoint accepts a JSON array of order objects.

Express orders are processed before standard orders. Each successful assignment reserves its resources before the next order is processed.

Orders with the same priority retain their relative input order.

### Verified Batch Test

| Processing Order | Order ID | Priority | Driver | Truck |
|---|---|---|---|---|
| 1 | BATCH002 | Express | D022 | T009 |
| 2 | BATCH001 | Standard | D014 | T010 |
| 3 | BATCH003 | Standard | D010 | T012 |

Test results:

- Total orders: 3
- Assigned: 3
- Unassigned: 0
- Duplicate driver assignments: 0
- Duplicate truck assignments: 0

### Empty Batch Response

An empty JSON array is accepted and returns:

```json
{
  "total_orders": 0,
  "assigned": 0,
  "unassigned": 0,
  "results": []
}
```

Batch results are returned in processing order.

## Assignment Lifecycle

```text
Incoming Order
      |
      v
Check Existing Active Assignment
      |
      +-- Exists --> Return Existing Assignment
      |
      v
Compatibility and Priority Checks
      |
      v
Compatible Resources Found?
      |
      +-- No --> Unassigned
      |
     Yes
      |
      v
Assigned and Resources Reserved
      |
      +-- Cancelled --> Resources Released
      |
      +-- Completed --> Resources Released
```

### Active Assignment

When an order is successfully assigned:

- The selected driver is reserved.
- The selected truck is reserved.
- The assignment is stored in memory.
- Reserved resources are excluded from subsequent routing requests.

### Duplicate Order Protection

Submitting an order with an existing active order ID returns the existing assignment instead of creating a new assignment.

This behaviour was manually verified by submitting the same order twice and confirming that:

- The driver ID remained unchanged.
- The truck ID remained unchanged.
- Only one active assignment existed for the order.

### Assignment Cancellation

```text
DELETE /assignments/{order_id}
```

Cancelling an active assignment releases its driver and truck and removes the assignment from the active assignment collection.

### Assignment Completion

```text
POST /assignments/{order_id}/complete
```

Completing an active assignment releases its driver and truck and removes the assignment from the active assignment collection.

Cancelled and completed assignments are not permanently stored.

## Concurrency Protection

Assignment operations are protected using Python's threading lock.

The lock protects resource selection, reservation, cancellation, and completion operations within a single server process.

Batch routing also uses the lock to prevent other assignment operations from interfering with resource allocation during batch processing.

This mechanism does not provide distributed concurrency protection across multiple server processes.

## Dataset Cleaning and Validation

The original order dataset contained 30 records.

Data validation identified the following issues:

| Order ID | Validation Issue |
|---|---|
| O0001 | Duplicate order ID |
| O0028 | Invalid order weight |
| O0028 | Invalid order volume |

The duplicate record and the record containing invalid weight and volume were removed from the operational dataset.

The original dataset was preserved for future validation testing.

### Dataset Files

| File | Description |
|---|---|
| `data/drivers.csv` | Driver details, eligibility, and availability |
| `data/trucks.csv` | Truck specifications, capabilities, and availability |
| `data/orders.csv` | Cleaned dataset containing 28 order records |
| `data/orders_invalid.csv` | Original dataset containing 30 order records, including validation errors |

### Validation Checks

The data validation module checks:

- Duplicate IDs
- Numeric constraints
- Depot consistency
- Licence types
- Order priorities
- Geographical coordinates
- Missing values

The validation module executes all implemented validation checks before returning the results.

### Running Data Validation

```bash
python -m app.data_validator
```

Verified output for the cleaned dataset:

```text
All data is valid!
```

The validator runs as a standalone module and is not automatically executed during API startup.

The invalid dataset is preserved separately and is not used as the default operational order dataset.

## Manual Testing

The application was manually tested using Swagger UI, Windows PowerShell, and curl.

### Functional Tests

- [x] API health check
- [x] Single order routing
- [x] Active duplicate order protection
- [x] Driver reservation
- [x] Truck reservation
- [x] Empty assignment listing
- [x] Retrieve individual assignment
- [x] Cancel assignment
- [x] Resource release after cancellation
- [x] Complete assignment
- [x] Resource release after completion
- [x] Batch routing and express priority

### Edge-Case Tests

| Test | Expected Behaviour | Result |
|---|---|---|
| Invalid weight and volume | HTTP 422 validation error | Passed |
| Excessive cargo capacity | Order remains unassigned | Passed |
| Pickup outside depot coverage | Order remains unassigned | Passed |
| Nonexistent assignment retrieval | HTTP 404 | Passed |
| Duplicate active order submission | Existing assignment returned without duplication | Passed |
| Empty batch request | HTTP 200 with zero orders | Passed |

### Additional Tests

| Test | Expected Behaviour | Result |
|---|---|---|
| Invalid batch request format | HTTP 422 | Passed |
| Cancel nonexistent assignment | HTTP 404 | Passed |

### Manual Test Summary

| Test Category | Passed | Total |
|---|---:|---:|
| Functional tests | 12 | 12 |
| Edge-case tests | 6 | 6 |
| Additional tests | 2 | 2 |
| **Total** | **20** | **20** |

All planned manual tests passed successfully.

Test assignments were cancelled or completed as part of resource lifecycle testing and cleanup.

These results represent manual verification of the tested scenarios and do not constitute comprehensive automated test coverage.

## Known Limitations

- Active assignments are stored in memory and are lost when the application restarts.
- Assignment history is not permanently stored.
- Duplicate order protection applies only to active assignments.
- An existing active order ID returns its original assignment even if a subsequent request contains modified order details.
- Repeated order IDs within a batch may be counted as multiple assigned results even though only one active assignment exists for that ID.
- Thread locking protects a single server process, not multiple server workers.
- Distances are geographical straight-line estimates rather than actual road distances.
- Trip duration uses a fixed average travel speed and does not account for live traffic conditions.
- Completing an assignment does not update accumulated driver working hours or vehicle location.
- Batch routing uses sequential allocation rather than global fleet optimization.
- Dataset validation must be executed separately.
- Authentication and authorization are not implemented.
- Automated unit, integration, and concurrency testing are not yet implemented.

## Future Enhancements

- Persistent database integration
- Historical assignment tracking
- Persistent order lifecycle management
- Improved duplicate request handling
- Driver working hours management
- Real-time vehicle location tracking
- Road-based distance and traffic integration
- Authentication and authorization
- Automated unit and integration testing
- Concurrent request and load testing
- Distributed resource reservation
- Advanced fleet optimization
- Docker containerization
- Cloud deployment
- Monitoring and logging

## Project Status

The core order routing API, resource reservation, assignment lifecycle management, priority-based batch routing, and dataset validation are implemented.

All 20 planned and additional manual test scenarios have passed.

The project is currently a functional backend prototype suitable for demonstrating REST API development, logistics routing logic, resource allocation, input validation, and backend system design.

Production deployment would require persistent storage, security controls, automated testing, and additional infrastructure improvements.

## Author

**Anil Reddy**

GitHub: [Anilreddy7979](https://github.com/Anilreddy7979)

---

Built as a Python backend project demonstrating REST API development, geographical distance calculation, priority-based routing, resource reservation, concurrency protection, data validation, and assignment lifecycle management.