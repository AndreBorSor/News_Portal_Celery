from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    #path('news/', include('news.urls', namespace='news')),
    path('', include('news.urls', namespace='news')),

    path('sign/', include('sign.urls', namespace='sign')),
    path('accounts/', include('allauth.urls')),  # 👈 ОБЯЗАТЕЛЬНО для account_login/logout/signup
    path('', include('news.urls')),  # чтобы главная была новостями
]
