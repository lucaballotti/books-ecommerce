from django.db import models
from django.conf import settings
from catalogo.models import Book
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

class Recensione(models.Model):
    libro = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='recensioni')
    utente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)  # CAMBIATO QUESTA RIGA
    valutazione = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Valutazione da 1 a 5 stelle"
    )
    commento = models.TextField(blank=True, null=True, help_text="Commento opzionale")
    data_creazione = models.DateTimeField(auto_now_add=True)
    data_modifica = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('libro', 'utente')
        ordering = ['-data_creazione']

    def __str__(self):
        return f"{self.utente.username} - {self.libro.titolo} ({self.valutazione}/5)"

@receiver([post_save, post_delete], sender=Recensione)
def aggiorna_media_valutazioni(sender, instance, **kwargs):
    libro = instance.libro
    recensioni = libro.recensioni.all()
    if recensioni:
        media = sum(r.valutazione for r in recensioni) / len(recensioni)
        libro.media_valutazioni = round(media, 1)
    else:
        libro.media_valutazioni = None
    libro.save()