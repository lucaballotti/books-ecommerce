from django.urls import path
from . import views

urlpatterns = [
    path('', views.catalogo, name='catalogo'),
    path('aggiorna_carrello/', views.aggiorna_carrello, name='aggiorna_carrello'),
]
