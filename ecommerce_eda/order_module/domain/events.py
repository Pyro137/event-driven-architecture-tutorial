from dataclasses import dataclass,field
from decimal import Decimal
from uuid import UUID, uuid4
from shared_kernel.events import BaseEvent


@dataclass(frozen=True)
class OrderPlacedEvent(BaseEvent):
    order_id: UUID = field(default=uuid4)
    customer_id: str = field(default="")
    product_id:str = field(default="")
    quantity:int = field(default=0)
    total_price:Decimal = field(default=Decimal("0"))
    
    def to_dict(self)-> dict:
        base = super().to_dict()
        base.update({
            "order_id": str(self.order_id),
            "customer_id": self.customer_id,
            "product_id": self.product_id,
            "quantity": str(self.quantity),
            "total_price": str(self.total_price)
        }
        )
        return base