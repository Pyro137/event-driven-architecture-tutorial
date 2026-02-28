import redis
from loguru import logger

from order_module.domain.events import OrderPlacedEvent
from order_module.application.ports.event_publisher_port import EventPublisher
from stock_module.domain.events import StockReservedEvent    

class StockService:
    def __init__(self, redis_client: redis.Redis,stream_publisher:EventPublisher) -> None:
        self._client = redis_client
        self._stream = "orders:placed"
        self._group = "stock_service_group"
        self._consumer = "stock_consumer_1"
        self._ensure_group()
        self.stream_publisher=stream_publisher
        self.products: dict = {"product_42":100}

    def _ensure_group(self) -> None:
        try:
            self._client.xgroup_create(
                name=self._stream,
                groupname=self._group,
                id="0",
                mkstream=True,
            )
            logger.info("Consumer group created", group=self._group)
        except Exception as exc:
            if "BUSYGROUP" in str(exc):
                logger.debug("Consumer group already exists", group=self._group)
            else:
                raise

    def _handle(self, fields: dict) -> None:
        event = OrderPlacedEvent.from_dict(fields)   # deserialize burada

        current_stock = self.products.get(event.product_id)

        if current_stock is None:
            raise ValueError(f"Product not found: {event.product_id}")

        if current_stock < event.quantity:
            raise ValueError(
                f"Insufficient stock: {event.product_id} has {current_stock}, requested {event.quantity}"
            )

        self.products[event.product_id] = current_stock - event.quantity
        
        stock_reserved_event = StockReservedEvent(
            order_id=event.order_id,
            product_id=event.product_id,
            quantity=event.quantity
        )
        
        self.stream_publisher.publish(stock_reserved_event)
        
        
        
        
        logger.info(
            f"Stock reduced: {event.product_id} | -{event.quantity} "
            f"| remaining: {self.products[event.product_id]} | order: {event.order_id}"
        )
        
    def run(self) -> None:
        logger.info("StockService started", stream=self._stream)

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
                        import traceback
                        print("HATA:", exc)
                        print(traceback.format_exc())
                        logger.error("Failed, not acked", entry_id=entry_id)