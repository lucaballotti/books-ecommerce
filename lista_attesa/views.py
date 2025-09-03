from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from catalogo.models import Book
from .models import ListaAttesa

@login_required
def lista_attesa(request):
    libri_attesa = ListaAttesa.objects.filter(user=request.user).select_related('libro')
    return render(request, 'lista_attesa/lista_attesa.html', {'libri_attesa': libri_attesa})

@login_required
def aggiungi_lista_attesa(request, book_id):
    if request.method == "POST":
        book = get_object_or_404(Book, id=book_id)
        ListaAttesa.objects.get_or_create(user=request.user, libro=book)
    return redirect('catalogo')

@login_required
def rimuovi_lista_attesa(request, entry_id):
    entry = get_object_or_404(ListaAttesa, id=entry_id, user=request.user)
    if request.method == "POST":
        entry.delete()
    return redirect('lista_attesa')