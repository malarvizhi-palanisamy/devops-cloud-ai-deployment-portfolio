from fastapi import FastAPI, HTTPException
from app.models import Order, OrderRequest
from app.orders import orders

app = FastAPI(
    title="E-commerce Order Management API",
    version="1.0"
)


@app.get("/")
def home():
    return {"message": "Welcome to E-commerce Order Management API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/environment")
def environment():
    return {
        "application": "E-commerce Order API",
        "environment": "development",
        "version": "1.0"
    }


@app.get("/orders")
def get_orders():
    return orders


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    for order in orders:
        if order.order_id == order_id:
            return order

    raise HTTPException(status_code=404, detail="Order not found")


@app.post("/orders", status_code=201)
def create_order(request: OrderRequest):
    new_order = Order(
        order_id=len(orders) + 1,
        customer_name=request.customer_name,
        product=request.product,
        quantity=request.quantity
    )

    orders.append(new_order)

    return new_order