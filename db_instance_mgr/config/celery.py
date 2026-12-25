import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("db_instance_mgr")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "rotate-instance-passwords": {
        "task": "inventory.tasks.rotate_all_passwords",
        "schedule": crontab(minute=5, hour="*/12"),
    },
    "daily-instance-stats": {
        "task": "stats.tasks.build_daily_instance_stats",
        "schedule": crontab(minute=0, hour=0),
    },
}
