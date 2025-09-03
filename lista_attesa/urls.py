from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_attesa, name='lista_attesa'),
    path('aggiungi/<int:book_id>/', views.aggiungi_lista_attesa, name='aggiungi_lista_attesa'),
    path('rimuovi/<int:entry_id>/', views.rimuovi_lista_attesa, name='rimuovi_lista_attesa'),
]