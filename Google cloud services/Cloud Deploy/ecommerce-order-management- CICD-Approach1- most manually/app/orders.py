from app.models import Order

orders = [
    Order(
        order_id=1,
        customer_name="Arun",
        product="Laptop",
        quantity=1,
        status="Created"
    ),
    Order(
        order_id=2,
        customer_name="Priya",
        product="Mobile",
        quantity=2,
        status="Processing"
    )
]