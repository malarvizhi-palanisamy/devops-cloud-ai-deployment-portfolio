from pydantic import BaseModel
from typing import Optional


class Order(BaseModel):
    order_id: int
    customer_name: str
    product: str
    quantity: int
    status: str = "Created"


class OrderRequest(BaseModel):
    customer_name: str
    product: str
    quantity: int