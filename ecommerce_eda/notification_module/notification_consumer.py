import json
import time
import redis
from loguru import logger

class NotificationService:
    def __init__(self,redis_client: redis.Redis):
        self.channel="orders:notifications"
        self.pubsub=redis_client.pubsub()
        self.pubsub.subscribe(self.channel)
    
    def handle(self,message):
        if message["type"] != "message":
            return
        data = json.loads(message["data"])
        order_id=data["order_id"]
        customer_id=data["customer_id"]
        
        logger.info(f"Notification sent to {customer_id} for order {order_id}")
    
    def run(self):
        logger.info(f"Notification service started")
        while True:
            message=self.pubsub.get_message(ignore_subscribe_messages=False)
            if message:
                self.handle(message)
                time.sleep(0.1)
