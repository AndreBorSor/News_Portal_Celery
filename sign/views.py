from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic.edit import CreateView
from django.utils import timezone
from news.models import Author, Post
from .utils import get_group


def confirm_logout(request):
    return render(request, 'sign/confirm_logout.html')


@login_required
def user_profile(request):
    user = request.user

    # Проверяем, состоит ли пользователь в группах
    is_author = user.groups.filter(name='authors').exists()
    is_subscribed = user.groups.filter(name='subscribers').exists()

    # Проверяем, является ли пользователь автором хотя бы одной новости
    has_posts = False
    author = Author.objects.filter(authorUser=user).first()
    if author:
        has_posts = Post.objects.filter(author=author).exists()

    context = {
        'user': user,
        'is_author': is_author,
        'is_subscribed': is_subscribed,
        'has_posts': has_posts,
        'author': author,
    }

    return render(request, 'sign/profile.html', context)


class SignUpView(CreateView):
    form_class = UserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'sign/signup.html'


@login_required
def subscribe(request):
    group_subscribers = get_group('subscribers')
    if not request.user.groups.filter(name='subscribers').exists():
        request.user.groups.add(group_subscribers)
        messages.success(request, "Вы подписались на уведомления!", extra_tags='subscribers')
    else:
        messages.info(request, "Вы уже подписаны на уведомления.")
    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required
def unsubscribe(request):
    group_subscribers = get_group('subscribers')
    if request.user.groups.filter(name='subscribers').exists():
        request.user.groups.remove(group_subscribers)
        messages.warning(request, "Вы отписались от уведомлений.", extra_tags='subscribers')
    else:
        messages.info(request, "Вы не были подписаны.")
    return redirect(request.META.get('HTTP_REFERER', '/'))


@login_required
def be_author(request):
    # создаём автора, если ещё нет
    Author.objects.get_or_create(authorUser=request.user)

    # добавляем пользователя в группу authors
    group_author = get_group('authors')
    if not request.user.groups.filter(name='authors').exists():
        request.user.groups.add(group_author)
        messages.success(request, "✅ Вы стали автором!", extra_tags='authors')
    else:
        messages.info(request, "⚠ Вы уже являетесь автором.", extra_tags='authors')

    return redirect(request.META.get('HTTP_REFERER', '/'))
