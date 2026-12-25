import logging

from django.db import transaction
from django.db.models import Count
from django.utils import timezone
from django.utils.dateparse import parse_date

from inventory.models import Cluster, DatabaseInstance
from stats.models import DailyInstanceStat

logger = logging.getLogger("stats")


def build_daily_stats(stat_date=None):
    if isinstance(stat_date, str):
        stat_date = parse_date(stat_date)
    if stat_date is None:
        stat_date = timezone.localdate()

    clusters = list(Cluster.objects.select_related("department").all())
    counts = {
        row["cluster_id"]: row["cnt"]
        for row in DatabaseInstance.objects.filter(status=DatabaseInstance.Status.ACTIVE)
        .values("cluster_id")
        .annotate(cnt=Count("id"))
    }

    rows = [
        DailyInstanceStat(
            stat_date=stat_date,
            department_id=cluster.department_id,
            cluster_id=cluster.id,
            instance_count=counts.get(cluster.id, 0),
        )
        for cluster in clusters
    ]

    with transaction.atomic():
        DailyInstanceStat.objects.filter(stat_date=stat_date).delete()
        if rows:
            DailyInstanceStat.objects.bulk_create(rows)

    logger.info("日统计完成 date=%s clusters=%s", stat_date, len(rows))
    return {
        "stat_date": str(stat_date),
        "cluster_count": len(rows),
        "active_instance_count": sum(counts.values()),
        "scope": "active_instances_only",
    }
