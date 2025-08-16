from django.urls import path
from . import views

urlpatterns = [
    path('', views.index_view, name='index'),
    path('upload/', views.upload_view, name='upload'),  # non-JS fallback (renders result.html)
    path('api/predict', views.api_predict, name='api_predict'),
]
