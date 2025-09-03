from django.urls import path
from . import views

urlpatterns = [
    path('', views.filtraggio, name='filtraggio'),
]