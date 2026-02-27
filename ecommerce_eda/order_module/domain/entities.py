from dataclasses import dataclass,field
from decimal import Decimal
from uuid import UUID,uuid4


@dataclass
class Order:
    order_id: UUID
    customer_id: str
    product_id:str
    quantity: int
    price: Decimal
    status: str = field(default="PENDING")