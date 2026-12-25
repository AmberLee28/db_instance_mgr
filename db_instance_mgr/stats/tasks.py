import logging

from celery import shared_task

from common.locks import redis_lock
from stats.services import build_daily_stats

logger = logging.getLogger("stats")


@shared_task(bind=True, name="stats.tasks.build_daily_instance_stats")
def build_daily_instance_stats(self, stat_date=None):
    with redis_lock("lock:daily_instance_stats", ttl_seconds=3600) as acquired:
        if not acquired:
            logger.warning("日统计任务已在执行，本次跳过")
            return {"skipped": True, "reason": "locked"}
        result = build_daily_stats(stat_date=stat_date)
        result["skipped"] = False
        return result
