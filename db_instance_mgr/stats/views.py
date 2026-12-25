from rest_framework import mixins, viewsets

from stats.models import DailyInstanceStat
from stats.serializers import DailyInstanceStatSerializer


class DailyInstanceStatViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """
    查询日统计。只提供列表，不提供增删改
    """

    serializer_class = DailyInstanceStatSerializer
    filterset_fields = ["stat_date", "department", "cluster"]
    ordering_fields = ["stat_date", "instance_count"]

    def get_queryset(self):
        return DailyInstanceStat.objects.select_related("department", "cluster")
