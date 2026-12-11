from django.urls import path

from . import api_views, views

app_name = 'articles'

urlpatterns = [
    # HTML-интерфейс (пути соответствуют условию задания)
    path('articles', views.article_list, name='list'),
    path('articles/create', views.article_create, name='create'),
    path('articles/<int:pk>/edit', views.article_edit, name='edit'),
    path('articles/<int:pk>/delete', views.article_delete, name='delete'),

    # JSON API
    path('api/articles', api_views.articles_api, name='api-list'),
    path('api/articles/<int:pk>', api_views.articles_api, name='api-detail'),
]
