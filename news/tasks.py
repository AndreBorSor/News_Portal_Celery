
import logging
from datetime import timedelta
from django.utils import timezone
from .models import Post

from django.core.mail import send_mail
from celery import shared_task

logger = logging.getLogger(__name__)

@shared_task
def subscribers_notification_task(**params):
    result = send_mail(**params)
    logger.info(f"Отправлено писем: {result} -> {params.get('subject')}")
    return result

@shared_task
def post_limit_notification_task(author_id):
    before_datetime = timezone.now() - timedelta(days=1)
    posts_count = Post.objects.filter(author_id=author_id, dataCreations__gte=before_datetime).count()
    return posts_count

@shared_task
def post_rejected_delete():
    Post.objects.filter(status='rejected').delete()