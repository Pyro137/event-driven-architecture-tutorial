import json
import time
import redis
from loguru import logger

class NotificationService:
    def __init__(self,redis_client: redis.Redis):
        self.pubsub=redis_client.pubsub()
        self.pubsub.subscribe(
            "orders:notifications",
            "inventory:reserved"
        )
    
        
    def handle(self, message) -> None:
        if message["type"] != "message":
            return
        data = json.loads(message["data"])
        event_type = data["event_type"]

        if event_type == "OrderPlacedEvent":
            logger.info(f"Sipariş alındı: {data['order_id']} - müşteri: {data['customer_id']}")
        elif event_type == "InventoryReservedEvent":
            logger.info(f"Stok rezerve edildi: {data['product_id']} - depo: {data['warehouse_id']}")
        else:
            logger.warning(f"Bilinmeyen event: {event_type}")
        
    def run(self):
        logger.info(f"Notification service started")
        while True:
            message=self.pubsub.get_message(ignore_subscribe_messages=False)
            if message:
                self.handle(message)
                time.sleep(0.1)
