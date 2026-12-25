import os

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


def _get_fernet() -> Fernet:
    key = settings.FIELD_ENCRYPTION_KEY or os.getenv("FIELD_ENCRYPTION_KEY", "")
    if not key:
        raise ImproperlyConfigured("缺少 FIELD_ENCRYPTION_KEY，无法加解密敏感字段")
    try:
        return Fernet(key.encode("utf-8"))
    except Exception as exc:
        raise ImproperlyConfigured("FIELD_ENCRYPTION_KEY 格式无效") from exc


def encrypt_text(plain: str) -> str:
    if plain is None:
        raise ValueError("明文不能为空")
    return _get_fernet().encrypt(plain.encode("utf-8")).decode("utf-8")


def decrypt_text(token: str) -> str:
    if not token:
        raise ValueError("密文不能为空")
    try:
        return _get_fernet().decrypt(token.encode("utf-8")).decode("utf-8")
    except InvalidToken as exc:
        raise ValueError("密文无法解密，请检查加密密钥") from exc
