
from threading import Lock

from fastapi import FastAPI, HTTPException

from app.schemas import OrderRequest
from app.data_loader import load_data
from app.routing import find_best_assignment


app = FastAPI(
    title="Order Routing API",
    description="API for assigning the best driver and truck to delivery orders.",
    version="1.0.0"
)


# Load CSV datasets
drivers, trucks, orders = load_data()


# Store active assignments in memory
active_assignments = {}

# Protect assignment operations from concurrent requests
assignment_lock = Lock()


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Order Routing API is running"
    }


@app.get("/drivers")
def get_drivers(available_only: bool = False):
    result = drivers

    if available_only:
        with assignment_lock:
            assigned_driver_ids = {
                assignment["assignment"]["driver_id"]
                for assignment in active_assignments.values()
            }

        result = result[
            (result["on_duty"] == True)
            & (~result["driver_id"].isin(assigned_driver_ids))
        ]

    return result.to_dict(orient="records")


@app.get("/trucks")
def get_trucks(available_only: bool = False):
    result = trucks

    if available_only:
        with assignment_lock:
            assigned_truck_ids = {
                assignment["assignment"]["truck_id"]
                for assignment in active_assignments.values()
            }

        result = result[
            (result["status"] == "available")
            & (~result["truck_id"].isin(assigned_truck_ids))
        ]

    return result.to_dict(orient="records")


def route_order_locked(order: OrderRequest):
    """Assign an order. Caller must hold assignment_lock."""

    # Return the existing assignment for a retry
    if order.order_id in active_assignments:
        return active_assignments[order.order_id]

    order_data = order.model_dump()

    # Identify resources already reserved by active orders
    assigned_driver_ids = {
        assignment["assignment"]["driver_id"]
        for assignment in active_assignments.values()
    }

    assigned_truck_ids = {
        assignment["assignment"]["truck_id"]
        for assignment in active_assignments.values()
    }

    # Exclude already assigned resources
    available_drivers = drivers[
        ~drivers["driver_id"].isin(assigned_driver_ids)
    ]

    available_trucks = trucks[
        ~trucks["truck_id"].isin(assigned_truck_ids)
    ]

    # Find the best available driver and truck
    assignment = find_best_assignment(
        order_data,
        available_drivers,
        available_trucks
    )

    if assignment is None:
        return {
            "status": "unassigned",
            "message": "No compatible unassigned driver and truck found",
            "order_id": order.order_id
        }

    response = {
        "status": "assigned",
        "message": "Order assigned successfully",
        "order_id": order.order_id,
        "assignment": assignment
    }

    # Reserve the driver and truck
    active_assignments[order.order_id] = response

    return response


@app.post("/orders/route")
def route_order(order: OrderRequest):
    with assignment_lock:
        return route_order_locked(order)


@app.post("/orders/route-batch")
def route_orders_batch(orders: list[OrderRequest]):
    """Process express orders before standard orders."""

    indexed_orders = list(enumerate(orders))

    sorted_orders = sorted(
        indexed_orders,
        key=lambda item: (
            0 if item[1].priority == "express" else 1,
            item[0]
        )
    )

    results = []

    with assignment_lock:
        for _, order in sorted_orders:
            results.append(route_order_locked(order))

    return {
        "total_orders": len(results),
        "assigned": sum(
            result["status"] == "assigned"
            for result in results
        ),
        "unassigned": sum(
            result["status"] == "unassigned"
            for result in results
        ),
        "results": results
    }


@app.get("/assignments")
def get_assignments():
    with assignment_lock:
        return list(active_assignments.values())


@app.get("/assignments/{order_id}")
def get_assignment(order_id: str):
    with assignment_lock:
        assignment = active_assignments.get(order_id)

        if assignment is None:
            raise HTTPException(
                status_code=404,
                detail=f"No active assignment found for order {order_id}"
            )

        return assignment


@app.delete("/assignments/{order_id}")
def cancel_assignment(order_id: str):
    with assignment_lock:
        assignment = active_assignments.pop(order_id, None)

        if assignment is None:
            raise HTTPException(
                status_code=404,
                detail=f"No active assignment found for order {order_id}"
            )

        return {
            "status": "cancelled",
            "message": "Assignment cancelled and resources released",
            "order_id": order_id,
            "assignment": assignment["assignment"]
        }


@app.post("/assignments/{order_id}/complete")
def complete_assignment(order_id: str):
    with assignment_lock:
        assignment = active_assignments.pop(order_id, None)

        if assignment is None:
            raise HTTPException(
                status_code=404,
                detail=f"No active assignment found for order {order_id}"
            )

        return {
            "status": "completed",
            "message": "Assignment completed and resources released",
            "order_id": order_id,
            "assignment": assignment["assignment"]
        }
