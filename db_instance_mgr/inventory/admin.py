from django.contrib import admin

from inventory.models import Cluster, DatabaseInstance, Department, PasswordRotationLog


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "code", "created_at")
    search_fields = ("name", "code")


@admin.register(Cluster)
class ClusterAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "department", "created_at")
    list_filter = ("department",)
    search_fields = ("name",)


@admin.register(DatabaseInstance)
class DatabaseInstanceAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "cluster",
        "db_type",
        "host",
        "port",
        "username",
        "status",
        "last_rotated_at",
        "last_probe_ok",
    )
    list_filter = ("status", "db_type", "cluster")
    search_fields = ("name", "host", "username")
    readonly_fields = (
        "password_encrypted",
        "last_rotated_at",
        "last_probe_ok",
        "last_probe_at",
        "created_at",
        "updated_at",
    )


@admin.register(PasswordRotationLog)
class PasswordRotationLogAdmin(admin.ModelAdmin):
    list_display = ("id", "instance", "success", "target_rotated", "rotated_at")
    list_filter = ("success", "target_rotated")
    readonly_fields = (
        "instance",
        "password_encrypted",
        "success",
        "target_rotated",
        "error_message",
        "rotated_at",
    )
