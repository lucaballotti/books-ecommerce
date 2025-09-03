from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .models import Vendita

def fornitore_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        if hasattr(request.user, 'user_type') and request.user.user_type == 'fornitore':
            return view_func(request, *args, **kwargs)
        return HttpResponseForbidden("Accesso riservato ai fornitori.")
    return _wrapped_view

@fornitore_required
def mie_vendite(request):
    vendite = Vendita.objects.filter(venditore=request.user)
    vendite_data = []
    profitto_totale = 0
    for v in vendite:
        profitto = v.quantita * v.prezzo_singolo
        vendite_data.append({
            "titolo": v.libro.titolo,
            "quantita_venduta": v.quantita,
            "prezzo_singolo": v.prezzo_singolo,
            "profitto": profitto,
        })
        profitto_totale += profitto
    return render(request, 'mie_vendite/mie_vendite.html', {
        "vendite": vendite_data,
        "profitto_totale": profitto_totale
    })