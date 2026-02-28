import json
from loguru import logger
from order_module.domain.entities import Order
from order_module.domain.events import OrderPlacedEvent
from shared_kernel.database import DatabaseClient


class OrderRepository:
    def __init__(self, db_client: DatabaseClient) -> None:
        self._db = db_client

    def save(self, order: Order, event: OrderPlacedEvent) -> None:
        conn = self._db.get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO orders VALUES (?,?,?,?,?,?)",
                (
                    str(order.order_id),
                    order.customer_id,
                    order.product_id,
                    order.quantity,
                    str(order.price),
                    order.status,
                ),
            )

            cursor.execute(
                "INSERT INTO outbox (event_id, event_type, payload, status, created_at) VALUES (?,?,?,?,?)",
                (
                    str(event.event_id),
                    event.event_type,
                    json.dumps(event.to_dict()),
                    "PENDING",
                    event.occurred_at.isoformat(),
                ),
            )

            conn.commit()
            logger.info("Order and event saved", order_id=str(order.order_id))

        except Exception:
            conn.rollback()
            logger.error("Transaction failed, rolled back", order_id=str(order.order_id))
            raise

        finally:
            conn.close()