from loguru import logger
import redis

from inventory_module.domain.events import InventoryReservedEvent
from stock_module.domain.events import StockReservedEvent
from order_module.application.ports.event_publisher_port import EventPublisher


class InventoryService:
    def __init__(self, redis_client: redis.Redis, stream_publisher: EventPublisher, pubsub_publisher:EventPublisher) -> None:
        self._client = redis_client
        self._stream_publisher = stream_publisher
        self.pubsub_publisher=pubsub_publisher
        self._stream = "stock:reserved"
        self._group = "inventory_service_group"
        self._consumer = "inventory_consumer_1"
        self._reservations = {}
        self._ensure_group()

    def _ensure_group(self) -> None:
        try:
            self._client.xgroup_create(
                name=self._stream,
                groupname=self._group,
                id="0",
                mkstream=True,
            )
        except Exception as exc:
            if "BUSYGROUP" in str(exc):
                logger.debug("Consumer group already exists", group=self._group)
            else:
                raise

    def _handle(self, fields: dict) -> None:
        event = StockReservedEvent.from_dict(fields)

        self._reservations[str(event.order_id)] = {
            "product_id": event.product_id,
            "quantity": event.quantity,
            "warehouse_id": "warehouse_1",
        }

        inventory_event = InventoryReservedEvent(
            order_id=event.order_id,
            product_id=event.product_id,
            quantity=event.quantity,
            warehouse_id="warehouse_1",
        )

        self._stream_publisher.publish(inventory_event)
        self.pubsub_publisher.publish(inventory_event)
        logger.info(
            f"Inventory reserved: {event.product_id} for order {event.order_id}"
        )

    def run(self) -> None:
        logger.info("InventoryService started", stream=self._stream)
        while True:
            response = self._client.xreadgroup(
                groupname=self._group,
                consumername=self._consumer,
                streams={self._stream: ">"},
                count=10,
                block=2000,
            )
            if not response:
                continue

            for _stream_name, entries in response:
                for entry_id, fields in entries:
                    try:
                        self._handle(fields)
                        self._client.xack(self._stream, self._group, entry_id)
                        logger.info("ACK sent", entry_id=entry_id)
                    except Exception as exc:
                        logger.error(
                            "Failed, not acked",
                            entry_id=entry_id,
                            error=str(exc),
                        )