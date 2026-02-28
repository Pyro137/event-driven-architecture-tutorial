# stock_module/domain/events.py
from dataclasses import dataclass, field
from uuid import UUID, uuid4
from shared_kernel.events import BaseEvent


@dataclass(frozen=True)
class StockReservedEvent(BaseEvent):
    order_id: UUID = field(default=None)
    product_id: str = field(default="")
    quantity: int = field(default=0)

    def to_dict(self) -> dict:
        base = super().to_dict()
        base.update({
            "order_id": str(self.order_id),
            "product_id": self.product_id,
            "quantity": str(self.quantity),
        })
        return base

    @classmethod
    def from_dict(cls, data: dict) -> "StockReservedEvent":
        return cls(
            order_id=UUID(data["order_id"]),
            product_id=data["product_id"],
            quantity=int(data["quantity"]),
        )