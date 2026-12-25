from django.urls import include, path
from rest_framework.routers import DefaultRouter

from inventory.views import ClusterViewSet, DatabaseInstanceViewSet, DepartmentViewSet

router = DefaultRouter()
router.register("departments", DepartmentViewSet, basename="department")  # 部门增删改查
router.register("clusters", ClusterViewSet, basename="cluster")  # 集群增删改查
router.register("instances", DatabaseInstanceViewSet, basename="instance")  # 实例增删改查、探测、轮换记录

urlpatterns = [
    path("", include(router.urls)),
]
