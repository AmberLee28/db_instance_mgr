from django.urls import include, path
from rest_framework.routers import DefaultRouter

from stats.views import DailyInstanceStatViewSet

router = DefaultRouter()
router.register("stats/daily", DailyInstanceStatViewSet, basename="daily-stat")  # 按部门、集群查询日统计

urlpatterns = [
    path("", include(router.urls)),
]
