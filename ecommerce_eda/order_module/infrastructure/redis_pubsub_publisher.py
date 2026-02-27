# order_module/infrastructure/redis_stream_publisher.py
import json

import redis
from loguru import logger
from redis.exceptions import RedisError
from shared_kernel.events import BaseEvent


class RedisPubSubPublisher:
    def __init__(self,client:redis.Redis):
        self._client=client
        
    def publish(self,event:BaseEvent):
        channel="orders:notifications"
        message=json.dumps(event.to_dict())
        try:
            self._client.publish(
                channel=channel,
                message=message,
            )
            logger.info(
                "Event published",
                event_type=event.event_type,
                event_id=str(event.event_id),
                channel=channel,
            )
        except RedisError as exc:
            logger.error(
                "Failed to publish event",
                event_type=event.event_type,
                error=str(exc),
            )
            raise