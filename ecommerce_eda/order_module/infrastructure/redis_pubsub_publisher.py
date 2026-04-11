# order_module/infrastructure/redis_stream_publisher.py
import json

import redis
from loguru import logger
from redis.exceptions import RedisError
from order_module.application.ports.event_publisher_port import EventPublisher
from shared_kernel.events import BaseEvent


class RedisPubSubPublisher(EventPublisher):
    def __init__(self,client:redis.Redis):
        self._client=client
        self.STREAM_ROUTES = {
            "OrderPlacedEvent":    "orders:placed",
            "StockReservedEvent":  "stock:reserved",
            "InventoryReservedEvent": "inventory:reserved",
        }
        
    def publish(self,event:BaseEvent):
        channel=self.STREAM_ROUTES.get(event.event_type)
        if not channel:
            raise ValueError(f"Unknown event type: {event.event_type}")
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
        
    def publish_raw(self,payload: dict):
        event_type= payload.get("event_type","")
        
        if event_type == "InventoryReservedEvent":
            channel = "inventory:reserved"
        else:
            channel= "orders:notifications"
            
        self._client.publish(channel,json.dumps(payload))