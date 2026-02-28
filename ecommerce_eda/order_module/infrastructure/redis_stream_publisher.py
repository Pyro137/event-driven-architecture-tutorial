# order_module/infrastructure/redis_stream_publisher.py
import redis
from loguru import logger
from redis.exceptions import RedisError
from shared_kernel.events import BaseEvent
from order_module.application.ports.event_publisher_port import EventPublisher


class RedisStreamPublisher(EventPublisher):
    def __init__(self, client: redis.Redis) -> None:
        self._client = client
        self.STREAM_ROUTES = {
            "OrderPlacedEvent":    "orders:placed",
            "StockReservedEvent":  "stock:reserved",
            "InventoryReservedEvent": "inventory:reserved",
        }
    def publish(self, event: BaseEvent) -> None:
        
        stream_name = self.STREAM_ROUTES.get(event.event_type)
        if not stream_name:
            raise ValueError(f"Unknown event type: {event.event_type}")
        fields = event.to_dict()
        try:
            self._client.xadd(stream_name, fields, maxlen=10_000)
            logger.info(
                "Event published",
                event_type=event.event_type,
                event_id=str(event.event_id),
                stream=stream_name,
            )
        except RedisError as exc:
            logger.error(
                "Failed to publish event",
                event_type=event.event_type,
                error=str(exc),
            )
            raise
        
    def publish_raw(self,payload: dict):
        self._client.xadd("orders:placed", {k: str(v) for k, v in payload.items()})