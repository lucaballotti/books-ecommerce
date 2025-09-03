from django.urls import path
from . import views

urlpatterns = [
    path('aggiungi/<int:libro_id>/', views.aggiungi_recensione, name='aggiungi_recensione'),
    path('aggiorna-valutazione/', views.aggiorna_valutazione, name='aggiorna_valutazione'),
]