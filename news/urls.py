from django.urls import path
from . import views

app_name = 'news'

urlpatterns = [
    path('', views.PostList.as_view(), name='news_list'),
    path('<int:pk>/', views.PostDetail.as_view(), name='news_detail'),
    path('create/', views.PostCreate.as_view(), name='news_create'),
    path('<int:pk>/edit/', views.PostUpdate.as_view(), name='news_edit'),
    path('<int:pk>/delete/', views.PostDelete.as_view(), name='news_delete'),
    path('author/<int:pk>/', views.AuthorDetailView.as_view(), name='author_detail'),
    path('search/', views.PostSearch.as_view(), name='search'),
    path('categories/', views.category_list, name='category_list'),
    path('subscribe/<int:pk>/', views.subscribe, name='subscribe'),
    path('unsubscribe/<int:pk>/', views.unsubscribe, name='unsubscribe'),
]
