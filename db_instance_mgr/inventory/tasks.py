import logging

from celery import shared_task
from django.conf import settings

from common.locks import redis_lock
from inventory.models import DatabaseInstance
from inventory.rotation import rotate_instance_password

logger = logging.getLogger("inventory")


@shared_task(bind=True, name="inventory.tasks.rotate_password_batch")
def rotate_password_batch(self, instance_ids):
    results = {"success": 0, "failed": 0, "items": []}
    for instance_id in instance_ids:
        item = rotate_instance_password(instance_id)
        results["items"].append(item)
        if item.get("success"):
            results["success"] += 1
        else:
            results["failed"] += 1
    logger.info(
        "密码轮换批次完成 success=%s failed=%s",
        results["success"],
        results["failed"],
    )
    return results


@shared_task(bind=True, name="inventory.tasks.rotate_all_passwords")
def rotate_all_passwords(self):
    with redis_lock("lock:rotate_all_passwords", ttl_seconds=6 * 3600) as acquired:
        if not acquired:
            logger.warning("密码轮换任务已在执行，本次跳过")
            return {"skipped": True, "reason": "locked"}

        batch_size = settings.ROTATE_BATCH_SIZE
        queryset = (
            DatabaseInstance.objects.filter(status=DatabaseInstance.Status.ACTIVE)
            .order_by("id")
            .values_list("id", flat=True)
        )
        batch = []
        batches = 0
        total = 0
        success = 0
        failed = 0
        for instance_id in queryset.iterator(chunk_size=batch_size):
            batch.append(instance_id)
            total += 1
            if len(batch) >= batch_size:
                result = rotate_password_batch(batch)
                success += result["success"]
                failed += result["failed"]
                batches += 1
                batch = []
        if batch:
            result = rotate_password_batch(batch)
            success += result["success"]
            failed += result["failed"]
            batches += 1

        logger.info(
            "密码轮换任务完成 total=%s batches=%s success=%s failed=%s",
            total,
            batches,
            success,
            failed,
        )
        return {
            "skipped": False,
            "total": total,
            "batches": batches,
            "success": success,
            "failed": failed,
        }
