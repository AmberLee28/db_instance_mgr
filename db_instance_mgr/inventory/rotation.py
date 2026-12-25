import logging

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from common.encryption import encrypt_text
from common.passwords import generate_password
from inventory.models import DatabaseInstance, PasswordRotationLog

logger = logging.getLogger("inventory")


def _rotate_mysql_password(instance: DatabaseInstance, old_password: str, new_password: str) -> None:
    import pymysql

    conn = pymysql.connect(
        host=instance.host,
        port=int(instance.port),
        user=instance.username,
        password=old_password,
        connect_timeout=5,
        read_timeout=5,
        write_timeout=5,
        charset="utf8mb4",
        autocommit=True,
    )
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "ALTER USER %s@%s IDENTIFIED BY %s",
                (instance.username, "%", new_password),
            )
    finally:
        conn.close()


def rotate_instance_password(instance_id: int) -> dict:
    instance = DatabaseInstance.objects.select_related("cluster").get(pk=instance_id)
    if instance.status != DatabaseInstance.Status.ACTIVE:
        return {"instance_id": instance_id, "success": False, "reason": "inactive"}

    new_password = generate_password()
    target_rotated = False

    try:
        if settings.ROTATE_PASSWORD_ON_TARGET and instance.db_type == DatabaseInstance.DbType.MYSQL:
            old_password = instance.get_password()
            _rotate_mysql_password(instance, old_password, new_password)
            target_rotated = True

        encrypted = encrypt_text(new_password)
        now = timezone.now()
        with transaction.atomic():
            instance.password_encrypted = encrypted
            instance.last_rotated_at = now
            instance.save(update_fields=["password_encrypted", "last_rotated_at", "updated_at"])
            PasswordRotationLog.objects.create(
                instance=instance,
                password_encrypted=encrypted,
                success=True,
                target_rotated=target_rotated,
            )
        return {
            "instance_id": instance_id,
            "success": True,
            "target_rotated": target_rotated,
        }
    except Exception as exc:
        logger.exception("实例 %s 密码轮换失败", instance_id)
        PasswordRotationLog.objects.create(
            instance=instance,
            password_encrypted="",
            success=False,
            target_rotated=target_rotated,
            error_message=str(exc)[:255],
        )
        return {
            "instance_id": instance_id,
            "success": False,
            "reason": str(exc)[:255],
            "target_rotated": target_rotated,
        }
