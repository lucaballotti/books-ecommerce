from django.shortcuts import render
from django.http import JsonResponse
from catalogo.models import Book
from lista_attesa.models import ListaAttesa

def catalogo(request):
    user = request.user
    # Ottieni tutti i libri inizialmente
    if user.is_authenticated:
        books = Book.objects.exclude(venditore=user)
        libri_in_attesa = set(ListaAttesa.objects.filter(user=user).values_list('libro_id', flat=True))
    else:
        books = Book.objects.all()
        libri_in_attesa = set()
    # Applica filtri se presenti
    prezzo_min = request.GET.get('prezzo_min')
    prezzo_max = request.GET.get('prezzo_max')
    categoria = request.GET.get('categoria')
    autore = request.GET.get('autore')
    if prezzo_min:
        try:
            books = books.filter(prezzo__gte=float(prezzo_min))
        except ValueError:
            pass
    if prezzo_max:
        try:
            books = books.filter(prezzo__lte=float(prezzo_max))
        except ValueError:
            pass
    if categoria:
        books = books.filter(categoria=categoria)
    if autore:
        books = books.filter(autore=autore)
    carrello = request.session.get("carrello", {})
    return render(request, 'catalogo/catalogo.html', {
        'books': books,
        'carrello': carrello,
        'libri_in_attesa': libri_in_attesa,
    })

def aggiorna_carrello(request):
    if request.method == "POST":
        book_id = request.POST.get("book_id")
        delta = int(request.POST.get("delta", 1))
        carrello = request.session.get("carrello", {})
        if book_id not in carrello:
            carrello[book_id] = 0
        carrello[book_id] += delta
        if carrello[book_id] < 1:
            del carrello[book_id]
        request.session["carrello"] = carrello
        return JsonResponse({"ok": True, "carrello": carrello})
    return JsonResponse({"ok": False})