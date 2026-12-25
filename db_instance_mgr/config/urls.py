from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),  # Django 后台
    path("api/", include("inventory.urls")),  # 部门、集群、实例、探测、轮换记录
    path("api/", include("stats.urls")),  # 日统计查询
]
