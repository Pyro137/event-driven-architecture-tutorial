# inventory_module/domain/events.py
from dataclasses import dataclass, field
from uuid import UUID
from shared_kernel.events import BaseEvent


@dataclass(frozen=True)
class InventoryReservedEvent(BaseEvent):
    order_id: UUID = field(default=None)
    product_id: str = field(default="")
    quantity: int = field(default=0)
    warehouse_id: str = field(default="warehouse_1")

    def to_dict(self) -> dict:
        base = super().to_dict()
        base.update({
            "order_id": str(self.order_id),
            "product_id": self.product_id,
            "quantity": str(self.quantity),
            "warehouse_id": self.warehouse_id,
        })
        return base

    @classmethod
    def from_dict(cls, data: dict) -> "InventoryReservedEvent":
        return cls(
            order_id=UUID(data["order_id"]),
            product_id=data["product_id"],
            quantity=int(data["quantity"]),
            warehouse_id=data["warehouse_id"],
        )