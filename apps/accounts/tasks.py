from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from apps.accounts.models import EmailVerificationCode


@shared_task
def delete_expired_verification_codes():
    one_hour_ago = timezone.now() - timedelta(hours=1)
    expired_codes = EmailVerificationCode.objects.filter(created_at__lt=one_hour_ago)
    count = expired_codes.count()
    expired_codes.delete()
    return f"{count} expired verification codes deleted."
