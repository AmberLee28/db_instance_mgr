from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models

from common.encryption import decrypt_text, encrypt_text

host_validator = RegexValidator(
    regex=r"^[A-Za-z0-9._:-]+$",
    message="host 只能是主机名或 IP，不能包含协议或路径",
)


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Department(TimeStampedModel):
    name = models.CharField("部门名称", max_length=64, unique=True)
    code = models.CharField("部门编码", max_length=32, unique=True)

    class Meta:
        db_table = "department"
        ordering = ["id"]

    def __str__(self):
        return self.name


class Cluster(TimeStampedModel):
    name = models.CharField("集群名称", max_length=64)
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="clusters",
        verbose_name="所属部门",
    )

    class Meta:
        db_table = "cluster"
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["department", "name"],
                name="uniq_cluster_department_name",
            )
        ]

    def __str__(self):
        return f"{self.department.code}/{self.name}"


class DatabaseInstance(TimeStampedModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "启用"
        INACTIVE = "inactive", "停用"

    class DbType(models.TextChoices):
        MYSQL = "mysql", "MySQL"
        POSTGRES = "postgres", "PostgreSQL"
        REDIS = "redis", "Redis"
        OTHER = "other", "其他"

    name = models.CharField("实例名称", max_length=64)
    cluster = models.ForeignKey(
        Cluster,
        on_delete=models.PROTECT,
        related_name="instances",
        verbose_name="所属集群",
    )
    db_type = models.CharField(
        "数据库类型",
        max_length=16,
        choices=DbType.choices,
        default=DbType.MYSQL,
    )
    host = models.CharField("主机", max_length=255, validators=[host_validator])
    port = models.PositiveIntegerField(
        "端口",
        validators=[MinValueValidator(1), MaxValueValidator(65535)],
    )
    username = models.CharField("账号", max_length=64)
    password_encrypted = models.TextField("加密密码")
    status = models.CharField(
        "状态",
        max_length=16,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    last_rotated_at = models.DateTimeField("上次轮换时间", null=True, blank=True)
    last_probe_ok = models.BooleanField("最近探测是否可达", null=True, blank=True)
    last_probe_at = models.DateTimeField("最近探测时间", null=True, blank=True)

    class Meta:
        db_table = "database_instance"
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["cluster", "name"],
                name="uniq_instance_cluster_name",
            ),
            models.UniqueConstraint(
                fields=["host", "port"],
                name="uniq_instance_host_port",
            ),
        ]
        indexes = [
            models.Index(fields=["cluster", "status"], name="idx_instance_cluster_status"),
            models.Index(fields=["status", "last_rotated_at"], name="idx_instance_rotate"),
        ]

    def __str__(self):
        return f"{self.name}({self.host}:{self.port})"

    def set_password(self, plain: str) -> None:
        self.password_encrypted = encrypt_text(plain)

    def get_password(self) -> str:
        return decrypt_text(self.password_encrypted)


class PasswordRotationLog(models.Model):
    instance = models.ForeignKey(
        DatabaseInstance,
        on_delete=models.CASCADE,
        related_name="rotation_logs",
        verbose_name="实例",
    )
    password_encrypted = models.TextField("加密后的新密码", blank=True, default="")
    success = models.BooleanField("是否成功", default=False)
    target_rotated = models.BooleanField("是否已改目标库密码", default=False)
    error_message = models.CharField("失败原因", max_length=255, blank=True, default="")
    rotated_at = models.DateTimeField("轮换时间", auto_now_add=True)

    class Meta:
        db_table = "password_rotation_log"
        ordering = ["-id"]
        indexes = [
            models.Index(fields=["instance", "rotated_at"], name="idx_rotation_instance_time"),
        ]

    def __str__(self):
        return f"{self.instance_id} @ {self.rotated_at}"
