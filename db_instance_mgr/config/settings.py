import os
from pathlib import Path

import pymysql
from dotenv import load_dotenv

pymysql.version_info = (1, 4, 6, "final", 0)
pymysql.install_as_MySQLdb()

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "dev-only-secret-key-change-me")
DEBUG = os.getenv("DJANGO_DEBUG", "true").lower() == "true"
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "django_filters",
    "inventory",
    "stats",
]

MIDDLEWARE = [
    "common.middleware.RequestTimingMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# True = 线上环境；False = 本地环境（部署/本地切换只改这一处）
USE_ONLINE = False

if USE_ONLINE:
    # 线上 MySQL
    _MYSQL_DEFAULTS = {
        "HOST": "10.168.1.1",
        "PORT": "3306",
        "NAME": "db_instance_mgr",
        "USER": "root",
        "PASSWORD": "dkfhdNUjLtD12025c",
    }
    # 线上 Redis，先与本地相同，部署时再改
    _REDIS_DEFAULTS = {
        "HOST": "127.0.0.1",
        "PORT": "6379",
        "PASSWORD": "",
        "BROKER_DB": "0",
        "RESULT_DB": "1",
    }
else:
    # 本地 MySQL
    _MYSQL_DEFAULTS = {
        "HOST": "127.0.0.1",
        "PORT": "3306",
        "NAME": "db_instance_mgr",
        "USER": "root",
        "PASSWORD": "123456",
    }
    # 本地 Redis
    _REDIS_DEFAULTS = {
        "HOST": "127.0.0.1",
        "PORT": "6379",
        "PASSWORD": "",
        "BROKER_DB": "0",
        "RESULT_DB": "1",
    }


def _redis_url(db):
    password = _REDIS_DEFAULTS["PASSWORD"]
    auth = f":{password}@" if password else ""
    return f"redis://{auth}{_REDIS_DEFAULTS['HOST']}:{_REDIS_DEFAULTS['PORT']}/{db}"


DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "HOST": os.getenv("MYSQL_HOST", _MYSQL_DEFAULTS["HOST"]),
        "PORT": os.getenv("MYSQL_PORT", _MYSQL_DEFAULTS["PORT"]),
        "NAME": os.getenv("MYSQL_NAME", _MYSQL_DEFAULTS["NAME"]),
        "USER": os.getenv("MYSQL_USER", _MYSQL_DEFAULTS["USER"]),
        "PASSWORD": os.getenv("MYSQL_PASSWORD", _MYSQL_DEFAULTS["PASSWORD"]),
        "OPTIONS": {
            "charset": "utf8mb4",
            "init_command": "SET sql_mode='STRICT_TRANS_TABLES', default_storage_engine=INNODB",
        },
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "zh-hans"
TIME_ZONE = "Asia/Shanghai"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_PAGINATION_CLASS": "common.pagination.StandardPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "EXCEPTION_HANDLER": "common.exceptions.api_exception_handler",
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    ],
}

FIELD_ENCRYPTION_KEY = os.getenv("FIELD_ENCRYPTION_KEY", "")
ROTATE_PASSWORD_ON_TARGET = os.getenv("ROTATE_PASSWORD_ON_TARGET", "false").lower() == "true"
PROBE_TIMEOUT_SECONDS = float(os.getenv("PROBE_TIMEOUT_SECONDS", "3"))
PROBE_RATE_LIMIT_PER_MINUTE = int(os.getenv("PROBE_RATE_LIMIT_PER_MINUTE", "30"))
ROTATE_BATCH_SIZE = 200

CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", _redis_url(_REDIS_DEFAULTS["BROKER_DB"]))
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", _redis_url(_REDIS_DEFAULTS["RESULT_DB"]))
CELERY_TIMEZONE = TIME_ZONE
CELERY_ENABLE_UTC = False
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_ACKS_LATE = True
CELERY_WORKER_PREFETCH_MULTIPLIER = 1
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": CELERY_BROKER_URL,
    }
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {
            "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "standard",
        }
    },
    "loggers": {
        "request_timing": {"handlers": ["console"], "level": "INFO"},
        "inventory": {"handlers": ["console"], "level": "INFO"},
        "stats": {"handlers": ["console"], "level": "INFO"},
    },
}
