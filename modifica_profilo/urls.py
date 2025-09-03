from django.urls import path
from . import views

urlpatterns = [
    path('', views.modifica_profilo, name='modifica_profilo'),
]