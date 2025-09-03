from django.urls import path
from . import views

urlpatterns = [
    path('', views.gestisci_bilancio, name='gestisci_bilancio'),
    path('ricarica/', views.ricarica_bilancio, name='ricarica_bilancio'),
    path('preleva/', views.preleva_bilancio, name='preleva_bilancio'),
]