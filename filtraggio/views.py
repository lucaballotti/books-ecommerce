from django.shortcuts import render
from catalogo.models import Book

def filtraggio(request):
    categorie = Book.objects.values_list('categoria', flat=True).distinct().order_by('categoria')
    autori = Book.objects.values_list('autore', flat=True).distinct().order_by('autore')
    # Filtra i valori None e vuoti
    categorie = [cat for cat in categorie if cat]
    autori = [aut for aut in autori if aut]
    context = {
        'categorie': categorie,
        'autori': autori,
    }
    return render(request, 'filtraggio/filtraggio.html', context)