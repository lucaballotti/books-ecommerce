from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.core.mail import send_mail
from catalogo.models import Book
from lista_attesa.models import ListaAttesa
from recensioni.models import Recensione
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.http import JsonResponse


def fornitore_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if hasattr(request.user, 'user_type') and request.user.user_type == 'fornitore':
            return view_func(request, *args, **kwargs)
        return HttpResponseForbidden("Accesso riservato ai fornitori.")
    return _wrapped_view

@fornitore_required
def miei_annunci(request):
    books = Book.objects.filter(venditore=request.user)
    return render(request, 'miei_annunci/miei_annunci.html', {'books': books})

@fornitore_required
def elimina_annuncio(request, book_id):
    book = get_object_or_404(Book, id=book_id, venditore=request.user)
    if request.method == "POST":
        book.delete()
        messages.success(request, "Annuncio eliminato con successo!")
    return redirect('miei_annunci')

@fornitore_required
@require_POST
def aggiorna_quantita(request, book_id):
    book = get_object_or_404(Book, id=book_id, venditore=request.user)
    delta = int(request.POST.get('delta', 0))
    quantita_precedente = book.quantita
    nuova_quantita = book.quantita + delta
    if nuova_quantita < 0:
        nuova_quantita = 0
    book.quantita = nuova_quantita
    book.save()
    # Se la quantità era 0 e ora è > 0, invia email agli utenti in lista d'attesa
    if quantita_precedente == 0 and nuova_quantita > 0:
        utenti_in_attesa = ListaAttesa.objects.filter(libro=book)
        for attesa in utenti_in_attesa:
            send_mail(
                subject=f"Libro disponibile: {book.titolo}",
                message=f"Ciao {attesa.user.username},\n\nIl libro '{book.titolo}' di {book.autore} che avevi in lista d'attesa è ora disponibile!\n\nPrezzo: €{book.prezzo:.2f}\n\nVai al catalogo per acquistarlo!",
                from_email=None,
                recipient_list=[attesa.user.email],
                fail_silently=True,
            )
        # Rimuovi il libro dalla lista d'attesa di tutti gli utenti
        utenti_in_attesa.delete()
    return JsonResponse({'quantita': book.quantita})

@fornitore_required
def visualizza_recensioni(request, book_id):
    book = get_object_or_404(Book, id=book_id, venditore=request.user)
    recensioni = Recensione.objects.filter(libro=book).order_by('-data_creazione')
    return render(request, 'miei_annunci/visualizza_recensioni.html', {
        'book': book,
        'recensioni': recensioni
    })