from rest_framework import serializers

from stats.models import DailyInstanceStat


class DailyInstanceStatSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.name", read_only=True)
    cluster_name = serializers.CharField(source="cluster.name", read_only=True)

    class Meta:
        model = DailyInstanceStat
        fields = [
            "id",
            "stat_date",
            "department",
            "department_name",
            "cluster",
            "cluster_name",
            "instance_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields
