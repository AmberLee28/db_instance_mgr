import logging
from contextlib import contextmanager

import redis
from django.conf import settings

logger = logging.getLogger("inventory")


def _redis_client():
    return redis.Redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)


@contextmanager
def redis_lock(name: str, ttl_seconds: int = 3600):
    client = _redis_client()
    token = "1"
    acquired = bool(client.set(name, token, nx=True, ex=ttl_seconds))
    try:
        yield acquired
    finally:
        if acquired:
            try:
                client.delete(name)
            except Exception:
                logger.exception("释放任务锁失败: %s", name)
