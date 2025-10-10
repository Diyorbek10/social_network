from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from apps.posts.models import Post


@shared_task
def delete_old_posts():
    threshold_date = timezone.now() - timedelta(days=30)
    old_posts = Post.objects.filter(created_at__lt=threshold_date)
    count = old_posts.count()
    old_posts.delete()
    return f"{count} old posts deleted successfully."
