from django.urls import path
from . import views

urlpatterns = [
    path('', views.inserisci_annuncio, name='inserisci_annuncio'),
]