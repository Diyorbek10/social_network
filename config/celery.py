import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "delete_old_posts_daily": {
        "task": "apps.posts.tasks.delete_old_posts",
        "schedule": crontab(hour=0, minute=0),
    },
    "delete_expired_codes_daily": {
        "task": "apps.accounts.tasks.delete_expired_verification_codes",
        "schedule": crontab(hour=2, minute=0),
    },
}
