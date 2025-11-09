from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from .views import confirm_logout, user_profile, SignUpView, subscribe, unsubscribe, be_author

app_name = 'sign'  # ← обязательно для namespace

urlpatterns = [
    path('login/', LoginView.as_view(template_name='sign/login.html'), name='login'),
    path('logout/', LogoutView.as_view(template_name='sign/logout.html'), name='logout'),
    path('confirm/logout/', confirm_logout, name='confirm_logout'),
    path('profile/', user_profile, name='user_profile'),  # имя маршрута
    path('signup/', SignUpView.as_view(), name='signup'),
    path('subscribe/', subscribe, name='subscribe'),
    path('unsubscribe/', unsubscribe, name='unsubscribe'),
    path('be_author/', be_author, name='be_author'),
]

