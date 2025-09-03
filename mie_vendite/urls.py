from django.urls import path
from . import views

urlpatterns = [
    path('', views.mie_vendite, name='mie_vendite'),
]