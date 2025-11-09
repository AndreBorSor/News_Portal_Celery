from datetime import timezone, timedelta

from IPython.core.release import author
from django.utils import timezone
from django.conf import settings
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.core.mail import send_mail
from django.dispatch import  receiver
from django.db.models.signals import m2m_changed, pre_save
from .tasks import subscribers_notification_task, post_limit_notification_task

from .models import Category, Post

"""
@receiver(pre_save, sender=Post)
def post_limit_notification(sender, instance, *args, **kwargs):
    if instance.pk:
        return
    before_datetime=timezone.now() - timedelta(days=1)
    post_count = Post.objects.filter(author=instance.author, dataCreations__gte=before_datetime).count()
    if post_count>=3:
        raise PermissionDenied('Вы не можете создавать более 3-х постов в сутки')
"""


@receiver(pre_save, sender=Post)
def post_limit_notification(sender, instance,  *args, **kwargs):
    author_id = instance.author_id
    if instance.pk:
        return

    posts_count = post_limit_notification_task.delay(author_id)

    if posts_count.get (timeout=0.1) >=3:
        raise PermissionDenied('Вы не можете создавать более 3-х постов в сутки')


@receiver(m2m_changed, sender=Category.subscribers.through)
def subscribers_notification(sender, instance, action, pk_set, **kwargs):
    if action == "post_add":
        subject = 'Новая подписка'
        message_template = 'Привет, {username}! Вы подписались на категорию {category}!\n' \
                           'Список Ваших подписок: {categories}'
    elif action == "post_remove":
        subject = 'Отписка от категории'
        message_template = 'Привет, {username}! Вы отписались от категории {category}!\n' \
                           'Список Ваших подписок: {categories}'
    else:
        return  # другие действия игнорируем

    users = User.objects.filter(pk__in=pk_set)

    for user in users:
        params = {
            'subject': subject,
            'message': message_template.format(
                username=user.username,
                category=instance.name,
                categories=", ".join(cat.name for cat in user.categories.all())
            ),
            'from_email': settings.DEFAULT_FROM_EMAIL,
            'recipient_list': [user.email],
        }
        subscribers_notification_task.delay(**params)


