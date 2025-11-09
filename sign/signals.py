from allauth.account.signals import user_signed_up
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings

@receiver(user_signed_up)
def send_welcome_email(request, user, **kwargs):
    send_mail(
        'Добро пожаловать!',
        f'Здравствуйте, {user.username}! Вы успешно зарегистрировались на нашем сайте.',
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )