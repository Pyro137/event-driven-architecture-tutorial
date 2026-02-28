import time
import threading
from decimal import Decimal

from inventory_module.infrastructure.inventory_consumer import InventoryService
from notification_module.notification_consumer import NotificationService
from order_module.application.use_cases import PlaceOrderUseCase
from order_module.infrastructure.dead_letter_monitor import DeadLetterMonitor
from order_module.infrastructure.outbox_worker import OutboxWorker
from order_module.infrastructure.redis_pubsub_publisher import RedisPubSubPublisher
from order_module.infrastructure.redis_stream_publisher import RedisStreamPublisher
from order_module.infrastructure.sqlite_repository import OrderRepository
from shared_kernel.database import DatabaseClient
from shared_kernel.redis_client import RedisClient
from stock_module.infrastructure.stock_consumer import StockService


def create_infrastructure():
    database_client = DatabaseClient()
    database_client.initialize()

    redis_client = RedisClient()
    redis_client.connect()
    redis = redis_client.get_client()

    stream_publisher = RedisStreamPublisher(client=redis)
    pubsub_publisher = RedisPubSubPublisher(client=redis)

    return database_client, redis, stream_publisher, pubsub_publisher


def create_services(database_client, redis, stream_publisher, pubsub_publisher):
    order_repository = OrderRepository(database_client)
    place_order = PlaceOrderUseCase(repository=order_repository)

    outbox_worker = OutboxWorker(database_client, stream_publisher, pubsub_publisher)
    dead_letter_monitor = DeadLetterMonitor(database_client=database_client, redis_client=redis)

    stock_service = StockService(redis_client=redis, stream_publisher=stream_publisher)
    notification_service = NotificationService(redis_client=redis)
    inventory_service = InventoryService(
        redis_client=redis,
        stream_publisher=stream_publisher,
        pubsub_publisher=pubsub_publisher,
    )

    return place_order, [outbox_worker, dead_letter_monitor, stock_service, notification_service, inventory_service]


def start_background_services(services):
    threads = []
    for service in services:
        thread = threading.Thread(target=service.run, daemon=True)
        thread.start()
        threads.append(thread)
    return threads


def main():
    database_client, redis, stream_publisher, pubsub_publisher = create_infrastructure()

    place_order, background_services = create_services(
        database_client, redis, stream_publisher, pubsub_publisher
    )

    start_background_services(background_services)
    time.sleep(1)

    place_order.execute(
        customer_id="customer_1",
        product_id="product_42",
        quantity=20,
        price=Decimal("29.99"),
    )

    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
