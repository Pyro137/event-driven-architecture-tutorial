import time
import threading
from decimal import Decimal

from shared_kernel.redis_client import RedisClient
from order_module.infrastructure.redis_pubsub_publisher import RedisPubSubPublisher
from order_module.infrastructure.redis_stream_publisher import RedisStreamPublisher
from order_module.application.use_cases import PlaceOrderUseCase
from stock_module.stock_consumer import StockService
from notification_module.notification_consumer import NotificationService


redis_client = RedisClient()
redis_client.connect()
client = redis_client.get_client()

stream_publisher = RedisStreamPublisher(client=client)
pubsub_publisher = RedisPubSubPublisher(client=client)

use_case = PlaceOrderUseCase(
    stream_publisher=stream_publisher,
    pubsub_publisher=pubsub_publisher,
)

stock_service = StockService(redis_client=client)
notification_service = NotificationService(redis_client=client)

stock_thread = threading.Thread(target=stock_service.run, daemon=True)
notification_thread = threading.Thread(target=notification_service.run, daemon=True)

stock_thread.start()
notification_thread.start()

time.sleep(1)

use_case.execute(
    customer_id="customer_1",
    product_id="product_42",
    quantity=3,
    price=Decimal("29.99"),
)

while True:
    time.sleep(1)