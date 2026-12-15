

from fastapi import FastAPI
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
        result = result[result["on_duty"] == True]

    return result.to_dict(orient="records")



@app.get("/trucks")
def get_trucks(available_only: bool = False):
    result = trucks

    if available_only:
        result = result[result["status"] == "available"]

    return result.to_dict(orient="records")




@app.post("/orders/route")
def route_order(order: OrderRequest):
    order_data = order.model_dump()

    assignment = find_best_assignment(
        order_data,
        drivers,
        trucks
    )

    if assignment is None:
        return {
            "status": "unassigned",
            "message": "No compatible driver and truck found",
            "order_id": order.order_id
        }

    return {
        "status": "assigned",
        "message": "Order assigned successfully",
        "order_id": order.order_id,
        "assignment": assignment
    }
