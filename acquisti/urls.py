from django.urls import path
from . import views

urlpatterns = [
    path('', views.acquisti, name='acquisti'),
    path('conferma_ordine/', views.conferma_ordine, name='conferma_ordine'),
]
