from django.db import models

from inventory.models import Cluster, Department


class DailyInstanceStat(models.Model):
    stat_date = models.DateField("统计日期")
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="daily_stats",
        verbose_name="部门",
    )
    cluster = models.ForeignKey(
        Cluster,
        on_delete=models.PROTECT,
        related_name="daily_stats",
        verbose_name="集群",
    )
    instance_count = models.PositiveIntegerField("实例数量", default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "daily_instance_stat"
        ordering = ["-stat_date", "department_id", "cluster_id"]
        constraints = [
            models.UniqueConstraint(
                fields=["stat_date", "department", "cluster"],
                name="uniq_daily_stat_date_dept_cluster",
            )
        ]
        indexes = [
            models.Index(fields=["stat_date"], name="idx_daily_stat_date"),
        ]

    def __str__(self):
        return f"{self.stat_date} {self.department_id}/{self.cluster_id}: {self.instance_count}"
