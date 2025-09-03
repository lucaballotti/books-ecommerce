from django.db import models
from catalogo.models import Book
from django.conf import settings

class Vendita(models.Model):
    venditore = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    libro = models.ForeignKey(Book, on_delete=models.CASCADE)
    quantita = models.PositiveIntegerField()
    prezzo_singolo = models.DecimalField(max_digits=8, decimal_places=2)
    data = models.DateTimeField(auto_now_add=True)

    def profitto(self):
        return self.quantita * self.prezzo_singolo