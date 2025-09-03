from django import forms
from catalogo.models import Book

class InserisciAnnuncioForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['titolo', 'immagine', 'autore', 'numero_pagine', 'prezzo', 'categoria', 'descrizione', 'quantita']