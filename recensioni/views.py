from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from catalogo.models import Book
from .models import Recensione
from .forms import RecensioneForm

@login_required
def aggiungi_recensione(request, libro_id):
    libro = get_object_or_404(Book, id=libro_id)
    
    # Verifica se l'utente ha già recensito questo libro
    recensione_esistente = Recensione.objects.filter(libro=libro, utente=request.user).first()
    
    if request.method == 'POST':
        form = RecensioneForm(request.POST, instance=recensione_esistente)
        if form.is_valid():
            recensione = form.save(commit=False)
            recensione.libro = libro
            recensione.utente = request.user
            recensione.save()
            
            if recensione_esistente:
                messages.success(request, 'Recensione aggiornata con successo!')
            else:
                messages.success(request, 'Recensione aggiunta con successo!')
            
            return redirect('catalogo')
    else:
        form = RecensioneForm(instance=recensione_esistente)
    
    context = {
        'form': form,
        'libro': libro,
        'recensione_esistente': recensione_esistente,
        'tutte_recensioni': libro.recensioni.all()
    }
    return render(request, 'recensioni/recensioni.html', context)

@login_required
def aggiorna_valutazione(request):
    if request.method == 'POST':
        libro_id = request.POST.get('libro_id')
        valutazione = request.POST.get('valutazione')
        
        libro = get_object_or_404(Book, id=libro_id)
        recensione, created = Recensione.objects.get_or_create(
            libro=libro,
            utente=request.user,
            defaults={'valutazione': valutazione}
        )
        
        if not created:
            recensione.valutazione = valutazione
            recensione.save()
        
        return JsonResponse({
            'success': True,
            'media': float(libro.media_valutazioni or 0),
            'numero_recensioni': libro.numero_recensioni()
        })
    
    return JsonResponse({'success': False})