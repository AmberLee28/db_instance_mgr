from django.conf import settings
from django.core.cache import cache
from django.db.models import Count, ProtectedError
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from inventory.models import Cluster, DatabaseInstance, Department
from inventory.probe import probe_tcp
from inventory.serializers import (
    ClusterSerializer,
    DatabaseInstanceSerializer,
    DepartmentSerializer,
    PasswordRotationLogSerializer,
)


class DepartmentViewSet(viewsets.ModelViewSet):
    """
    部门增删改查
    """

    serializer_class = DepartmentSerializer
    search_fields = ["name", "code"]
    ordering_fields = ["id", "name", "created_at"]

    def get_queryset(self):
        return Department.objects.annotate(cluster_count=Count("clusters")).order_by("id")

    def destroy(self, request, *args, **kwargs):
        """删除部门。部门下还有集群时返回 400。"""
        instance = self.get_object()
        if instance.clusters.exists():
            return Response(
                {"detail": "部门下仍有集群，禁止删除"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().destroy(request, *args, **kwargs)


class ClusterViewSet(viewsets.ModelViewSet):
    """
    集群增删改查
    """

    serializer_class = ClusterSerializer
    filterset_fields = ["department"]
    search_fields = ["name"]
    ordering_fields = ["id", "name", "created_at"]

    def get_queryset(self):
        return (
            Cluster.objects.select_related("department")
            .annotate(instance_count=Count("instances"))
            .order_by("id")
        )

    def destroy(self, request, *args, **kwargs):
        """删除集群。集群下还有实例时返回 400。"""
        instance = self.get_object()
        if instance.instances.exists():
            return Response(
                {"detail": "集群下仍有实例，禁止删除"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "集群下仍有实例，禁止删除"},
                status=status.HTTP_400_BAD_REQUEST,
            )


class DatabaseInstanceViewSet(viewsets.ModelViewSet):
    """
    数据库实例增删改查，以及探测、轮换记录
    """

    serializer_class = DatabaseInstanceSerializer
    filterset_fields = ["cluster", "status", "db_type"]
    search_fields = ["name", "host", "username"]
    ordering_fields = ["id", "name", "created_at", "last_rotated_at"]

    def get_queryset(self):
        queryset = DatabaseInstance.objects.select_related(
            "cluster", "cluster__department"
        )
        department_id = self.request.query_params.get("department")
        if department_id:
            queryset = queryset.filter(cluster__department_id=department_id)
        return queryset

    @action(detail=True, methods=["post"], url_path="probe")
    def probe(self, request, pk=None):
        """POST /api/instances/{id}/probe/ ：探测该实例 host:port 是否 TCP 可达，并记录探测结果。"""
        limited = _probe_rate_limited(request)
        if limited:
            return limited

        instance = self.get_object()
        result = probe_tcp(
            instance.host,
            instance.port,
            timeout=settings.PROBE_TIMEOUT_SECONDS,
        )
        instance.last_probe_ok = result["reachable"]
        instance.last_probe_at = timezone.now()
        instance.save(update_fields=["last_probe_ok", "last_probe_at", "updated_at"])
        result.update(
            {
                "instance_id": instance.id,
                "host": instance.host,
                "port": instance.port,
            }
        )
        return Response(result)

    @action(detail=True, methods=["get"], url_path="rotation-logs")
    def rotation_logs(self, request, pk=None):
        """GET /api/instances/{id}/rotation-logs/ ：返回该实例最近 50 条密码轮换记录，不含密码。"""
        instance = self.get_object()
        logs = instance.rotation_logs.all()[:50]
        serializer = PasswordRotationLogSerializer(logs, many=True)
        return Response(serializer.data)


def _probe_rate_limited(request):
    """同一 IP 每分钟探测次数超限时返回 429，否则放行。"""
    ident = request.META.get("REMOTE_ADDR", "unknown")
    key = f"probe_rate:{ident}"
    try:
        current = cache.get(key, 0)
        if current >= settings.PROBE_RATE_LIMIT_PER_MINUTE:
            return Response(
                {"detail": "探测过于频繁，请稍后再试"},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
        cache.set(key, current + 1, timeout=60)
    except Exception:
        # Redis 短暂不可用时不阻断探测主流程
        pass
    return None
