
from django.core.mail import send_mail, EmailMultiAlternatives

from django.views.generic import ListView, DetailView, CreateView, DeleteView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.shortcuts import redirect
from datetime import datetime, timezone, timedelta
from django.conf import settings
from .models import Post, Author, Category
from .forms import PostForm
from .filters import PostFilter
from sign.utils import get_group
from django.contrib.auth.decorators import login_required


# === Список новостей ===
class PostList(LoginRequiredMixin, ListView):
    model = Post
    ordering = ['-dataCreations']
    template_name = 'news.html'
    context_object_name = 'posts'
    paginate_by = 10
    filterset_class = PostFilter
    login_url = '/accounts/login/'  # перенаправление неавторизованных

    def get_queryset(self):
        queryset = super().get_queryset()
        self.filterset = PostFilter(self.request.GET, queryset)
        return self.filterset.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filterset'] = self.filterset
        return context


# === Просмотр одной новости ===
class PostDetail(LoginRequiredMixin, DetailView):
    model = Post
    template_name = 'news_detail.html'
    context_object_name = 'post'
    login_url = '/accounts/login/'


# === Поиск новостей ===
class PostSearch(LoginRequiredMixin, ListView):
    model = Post
    template_name = 'search.html'
    context_object_name = 'news'
    queryset = Post.objects.all()
    login_url = '/accounts/login/'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['time_now'] = datetime.now()
        context['filter'] = PostFilter(self.request.GET, queryset=self.get_queryset())
        return context


# === Создание новости ===

class PostCreate(PermissionRequiredMixin, LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'create.html'
    # success_url = reverse_lazy('news')
    success_url = reverse_lazy('news:news_create')
    permission_required = ('news.add_post',)


# Экспееремент с меньше 3
"""
def get_context_data(self, **kwargs):
    contexext = super().get_context_data(**kwargs)
    before_datetime = timezone.now() - timedelta(days=1)
    post_count = Post.objects.filter(author=self.request.user.author, dataCreations__gte=before_datetime).count()
    context['post_limit'] = post_count < 3
    return create_or_edit(context,self.request.path)
"""
def form_valid(self, form):
        post = form.save(commit=False)
        post.author = Author.objects.get(authorUser=self.request.user)
        post.save()

        group_subscribers = get_group('subscribers')
        subscribers = group_subscribers.user_set.exclude(email='').exclude(email__isnull=True)

        if not subscribers:
            print("⚠️ Нет подписчиков для уведомления")
        else:
            for user in subscribers:
                try:
                    subject = f"Новая публикация: {post.title}"
                    from_email = settings.EMAIL_HOST_USER
                    to = [user.email]

                    # Персонализированное приветствие
                    text_content = f"Здравствуй, {user.username}. Новая статья в твоём любимом разделе!\n\n{post.title}\nСсылка: http://ваш_домен/news/{post.id}/"
                    html_content = f"""
                    <html>
                    <body>
                    <p>Здравствуй, <b>{user.username}</b>! Новая статья в твоём любимом разделе!</p>
                    <h2>{post.title}</h2>
                    <p><a href="http://ваш_домен/news/{post.id}/">Перейти к новости</a></p>
                    <hr>
                    <p>Это уведомление от вашего портала новостей.</p>
                    </body>
                    </html>
                    """

                    msg = EmailMultiAlternatives(subject, text_content, from_email, to)
                    msg.attach_alternative(html_content, "text/html")
                    msg.extra_headers = {
                        "Reply-To": from_email,
                        "List-Unsubscribe": "<mailto:{}>".format(from_email)
                    }

                    sent_count = msg.send()
                    print(f"✅ Письмо отправлено {user.username} ({user.email}), результат: {sent_count}")

                except Exception as e:
                    print(f"❌ Ошибка при отправке письма {user.username}: {e}")

        return super().form_valid(form)



# === Редактирование новости ===
class PostUpdate(LoginRequiredMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'edit.html'
    success_url = reverse_lazy('news:news_list')
    login_url = '/accounts/login/'

    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        # Только автор новости или админ может редактировать
        if obj.author.authorUser != request.user and not request.user.is_staff:
            return redirect('news:news_list')
        return super().dispatch(request, *args, **kwargs)


# === Удаление новости ===
class PostDelete(LoginRequiredMixin, DeleteView):
    model = Post
    template_name = 'delete.html'
    success_url = reverse_lazy('news:news_list')
    login_url = '/accounts/login/'

    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        # Только автор новости или админ может удалять
        if obj.author.authorUser != request.user and not request.user.is_staff:
            return redirect('news:news_list')
        return super().dispatch(request, *args, **kwargs)

class CategoryListView(ListView):
    model = Category
    template_name = 'category_list.html'
    context_object_name = 'categories'


from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Category, Post


@login_required
def category_list(request):
    categories = Category.objects.all()
    return render(request, 'news/category_list.html', {'categories': categories})

@login_required
def subscribe(request, pk):
    category = get_object_or_404(Category, pk=pk)

    if request.user not in category.subscribers.all():
        category.subscribers.add(request.user)
        messages.success(request, f"✅ Вы подписались на категорию «{category.name}».")
    else:
        messages.info(request, f"ℹ️ Вы уже подписаны на категорию «{category.name}».")

    # Безопасный редирект назад, иначе — на список категорий
    return redirect(request.META.get('HTTP_REFERER', 'category_list'))


@login_required
def unsubscribe(request, pk):
    category = get_object_or_404(Category, pk=pk)

    if request.user in category.subscribers.all():
        category.subscribers.remove(request.user)
        messages.success(request, f"❌ Вы отписались от категории «{category.name}».")
    else:
        messages.info(request, f"ℹ️ Вы не были подписаны на категорию «{category.name}».")

    return redirect(request.META.get('HTTP_REFERER', 'category_list'))


class AuthorDetailView(DetailView):
    model = Author
    template_name = 'news/author_detail.html'
    context_object_name = 'author'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        author = self.get_object()
        context['posts'] = Post.objects.filter(author=author).order_by('-dataCreations')
        return context