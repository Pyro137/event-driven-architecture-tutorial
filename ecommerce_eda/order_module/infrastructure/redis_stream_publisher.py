# order_module/infrastructure/redis_stream_publisher.py
import redis
from loguru import logger
from redis.exceptions import RedisError
from shared_kernel.events import BaseEvent


class RedisStreamPublisher:
    def __init__(self, client: redis.Redis) -> None:
        self._client = client

    def publish(self, event: BaseEvent) -> None:
        stream_name = "orders:placed"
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