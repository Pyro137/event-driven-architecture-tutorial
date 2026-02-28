import json
import time
from loguru import logger
from shared_kernel.database import DatabaseClient
from order_module.application.ports.event_publisher_port import EventPublisher


class OutboxWorker:
    MAX_RETRIES:int=3
    def __init__(
        self,
        db_client: DatabaseClient,
        stream_publisher: EventPublisher,
        pubsub_publisher: EventPublisher,
    ) -> None:
        self._db = db_client
        self._stream_publisher = stream_publisher
        self._pubsub_publisher = pubsub_publisher

    def run(self) -> None:
        logger.info("OutboxWorker started")
        while True:
            self._process_pending()
            time.sleep(1)

    def _process_pending(self) -> None:
        conn = self._db.get_connection()
        try:
            cursor = conn.cursor()
            rows = cursor.execute(
                "SELECT * FROM outbox WHERE status='PENDING' ORDER BY id ASC LIMIT 10"
            ).fetchall()

            if not rows:
                return

            for row in rows:
                payload = json.loads(row["payload"])
                try:
                    self._stream_publisher.publish_raw(payload)
                    self._pubsub_publisher.publish_raw(payload)
                    cursor.execute(
                        "UPDATE outbox SET status='PUBLISHED' WHERE event_id=?",
                        (row["event_id"],),
                    )
                    logger.info(
                        "Outbox event published",
                        event_id=row["event_id"],
                        event_type=row["event_type"],
                    )
                except Exception as exc:
                    new_retry_count= row["retry_count"] + 1
                    
                    if new_retry_count>= self.MAX_RETRIES:
                        cursor.execute(
                            "UPDATE outbox SET status='FAILED', retry_count=?, last_error=? WHERE event_id=?",
                            (new_retry_count, str(exc), row["event_id"]),
                        )
                        
                        logger.error(
                            f"Failed to publish outbox event max retries reached {row["event_id"]}",
                            event_id=row["event_id"],
                            error=str(exc),
                        )
                    else:
                        cursor.execute(
                            "UPDATE outbox SET retry_count=?, last_error=? WHERE event_id=?",
                            (new_retry_count, str(exc), row["event_id"]),
                        )
                        logger.info(f"Retry {new_retry_count}/{self.MAX_RETRIES}: {row["event_id"]}")

            conn.commit()

        finally:
            conn.close()