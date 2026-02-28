import time
import redis
from loguru import logger
from shared_kernel.database import DatabaseClient


class DeadLetterMonitor:
    DEAD_LETTER_STREAM = "orders:dead_letter"

    def __init__(self, database_client: DatabaseClient, redis_client: redis.Redis) -> None:
        self._db = database_client
        self._redis = redis_client

    def run(self) -> None:
        logger.info("DeadLetterMonitor started")
        while True:
            self._process_failed()
            time.sleep(5)

    def _process_failed(self) -> None:
        conn = self._db.get_connection()
        try:
            cursor = conn.cursor()
            rows = cursor.execute(
                "SELECT * FROM outbox WHERE status='FAILED' ORDER BY id ASC"
            ).fetchall()

            if not rows:
                return

            for row in rows:
                self._redis.xadd(
                    self.DEAD_LETTER_STREAM,
                    {
                        "event_id":    row["event_id"],
                        "event_type":  row["event_type"],
                        "payload":     row["payload"],
                        "retry_count": str(row["retry_count"]),
                        "last_error":  row["last_error"],
                    },
                )
                logger.error(
                    "Dead letter event",
                    event_id=row["event_id"],
                    event_type=row["event_type"],
                    last_error=row["last_error"],
                )
                cursor.execute(
                    "UPDATE outbox SET status='DEAD' WHERE event_id=?",
                    (row["event_id"],),
                )

            conn.commit()   # döngü dışında — tek seferde

        except Exception as exc:
            logger.error("DeadLetterMonitor failed", error=str(exc))
        finally:
            conn.close()