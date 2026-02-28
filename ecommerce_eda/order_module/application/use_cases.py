# order_module/application/use_cases.py
from decimal import Decimal
from uuid import uuid4
from loguru import logger
from order_module.infrastructure.sqlite_repository import OrderRepository
from order_module.domain.entities import Order
from order_module.domain.events import OrderPlacedEvent
from order_module.application.ports.event_publisher_port import EventPublisher


class PlaceOrderUseCase:
    def __init__(
        self, repository:OrderRepository
    ) -> None:
        self.repo=repository
    def execute(
        self,
        customer_id: str,
        product_id: str,
        quantity: int,
        price: Decimal,
    ) -> Order:
        order = Order(
            order_id=uuid4(),
            customer_id=customer_id,
            product_id=product_id,
            quantity=quantity,
            price=price,
        )

        event = OrderPlacedEvent(
            order_id=order.order_id,
            customer_id=customer_id,
            product_id=product_id,
            quantity=quantity,
            total_price=quantity * price,
        )

        self.repo.save(order=order,event=event)

        logger.info("Order placed", order_id=str(order.order_id))
        return order