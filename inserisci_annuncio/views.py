from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .forms import InserisciAnnuncioForm
from django.contrib import messages

def fornitore_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if hasattr(request.user, 'user_type') and request.user.user_type == 'fornitore':
            return view_func(request, *args, **kwargs)
        return HttpResponseForbidden("Accesso riservato ai fornitori.")
    return _wrapped_view

@fornitore_required
def inserisci_annuncio(request):
    if request.method == 'POST':
        form = InserisciAnnuncioForm(request.POST, request.FILES)
        if form.is_valid():
            annuncio = form.save(commit=False)
            annuncio.venditore = request.user
            annuncio.save()
            messages.success(request, "Annuncio inserito con successo!")
            return redirect('homepage')
        else:
            messages.error(request, "Errore nell'inserimento dell'annuncio. Controlla i dati e riprova.")
    else:
        form = InserisciAnnuncioForm()
    return render(request, 'inserisci_annuncio/inserisci_annuncio.html', {'form': form})