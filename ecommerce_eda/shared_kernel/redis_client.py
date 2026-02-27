# shared_kernel/redis_client.py
import redis
from loguru import logger


class RedisClient:
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0):
        self._host = host
        self._port = port
        self._db = db
        self._client: redis.Redis | None = None

    def connect(self) -> None:
        self._client = redis.Redis(
            host=self._host,
            port=self._port,
            db=self._db,
            decode_responses=True,
        )
        logger.info("Redis connection established", host=self._host, port=self._port)

    def get_client(self) -> redis.Redis:
        if self._client is None:
            raise RuntimeError("Redis client not connected. Call connect() first.")
        return self._client

    def close(self) -> None:
        if self._client:
            self._client.close()
            self._client = None
            logger.info("Redis connection closed.")