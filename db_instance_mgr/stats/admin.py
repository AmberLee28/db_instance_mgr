from django.contrib import admin

from stats.models import DailyInstanceStat


@admin.register(DailyInstanceStat)
class DailyInstanceStatAdmin(admin.ModelAdmin):
    list_display = ("id", "stat_date", "department", "cluster", "instance_count")
    list_filter = ("stat_date", "department", "cluster")
