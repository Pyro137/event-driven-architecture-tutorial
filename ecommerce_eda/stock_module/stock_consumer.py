import redis
from loguru import logger


class StockService:
    def __init__(self, redis_client: redis.Redis) -> None:
        self._client = redis_client
        self._stream = "orders:placed"
        self._group = "stock_service_group"
        self._consumer = "stock_consumer_1"
        self._ensure_group()

    def _ensure_group(self) -> None:
        try:
            self._client.xgroup_create(
                name=self._stream,
                groupname=self._group,
                id="0",
                mkstream=True,
            )
            logger.info("Consumer group created", group=self._group)
        except Exception as exc:
            if "BUSYGROUP" in str(exc):
                logger.debug("Consumer group already exists", group=self._group)
            else:
                raise

    def _handle(self, fields: dict) -> None:
        order_id = fields["order_id"]
        product_id = fields["product_id"]
        quantity = int(fields["quantity"])
        logger.info(
            f"Stock reducing: {product_id} -{quantity} for order {order_id}"
        )

    def run(self) -> None:
        logger.info("StockService started", stream=self._stream)

        while True:
            response = self._client.xreadgroup(
                groupname=self._group,
                consumername=self._consumer,
                streams={self._stream: ">"},
                count=10,
                block=2000,
            )

            if not response:
                continue

            for _stream_name, entries in response:
                for entry_id, fields in entries:
                    try:
                        self._handle(fields)
                        self._client.xack(self._stream, self._group, entry_id)
                        logger.info("ACK sent", entry_id=entry_id)
                    except Exception as exc:
                        logger.error(
                            "Failed, not acked",
                            entry_id=entry_id,
                            error=str(exc),
                        )