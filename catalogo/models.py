from django.db import models
from django.conf import settings

class Book(models.Model):
    CATEGORIE = [
        ('romanzo', 'Romanzo'),
        ('giallo', 'Giallo'),
        ('fantasy', 'Fantasy'),
        ('horror', 'Horror'),
        ('thriller', 'Thriller'),
        ('fantascienza', 'Fantascienza'),
        ('storico', 'Storico'),
        ('avventura', 'Avventura'),
        ('romantico', 'Romantico'),
        ('altro', 'Altro'),
    ]

    titolo = models.CharField(max_length=200)
    immagine = models.ImageField(upload_to='books/')
    autore = models.CharField(max_length=100)
    venditore = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'fornitore'},
        related_name='libri_venduti'
    )
    numero_pagine = models.PositiveIntegerField(null=True, blank=True)
    prezzo = models.PositiveIntegerField()
    categoria = models.CharField(max_length=30, choices=CATEGORIE)
    descrizione = models.TextField(blank=True)
    quantita = models.PositiveIntegerField(verbose_name="Quantità disponibile")
    media_valutazioni = models.DecimalField(max_digits=3, decimal_places=1, null=True, blank=True)

    def __str__(self):
        return self.titolo
    
    def numero_recensioni(self):
        return self.recensioni.count()
    
    def get_media_valutazioni(self):
        return self.media_valutazioni or 0