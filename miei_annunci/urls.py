from django.urls import path
from . import views

urlpatterns = [
    path('', views.miei_annunci, name='miei_annunci'),
    path('elimina/<int:book_id>/', views.elimina_annuncio, name='elimina_annuncio'),
    path('aggiorna_quantita/<int:book_id>/', views.aggiorna_quantita, name='aggiorna_quantita'),
    path('visualizza_recensioni/<int:book_id>/', views.visualizza_recensioni, name='visualizza_recensioni'),
]