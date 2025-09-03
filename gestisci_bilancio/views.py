from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

@login_required
def gestisci_bilancio(request):
    bilancio = request.user.bilancio  # Assicurati che il modello User abbia il campo 'bilancio'
    return render(request, 'gestisci_bilancio/gestisci_bilancio.html', {'bilancio': bilancio})

@login_required
def ricarica_bilancio(request):
    if request.method == "POST":
        importo = request.POST.get("importo_ricarica")
        if not importo:
            messages.error(request, "Inserisci un importo da ricaricare.")
        else:
            try:
                importo = float(importo)
                if importo <= 0:
                    messages.error(request, "L'importo deve essere positivo.")
                else:
                    request.user.bilancio += importo
                    request.user.save()
                    messages.success(request, f"Ricarica effettuata: +{importo:.2f} €")
            except ValueError:
                messages.error(request, "Importo non valido.")
    return redirect('gestisci_bilancio')

@login_required
def preleva_bilancio(request):
    if request.method == "POST":
        importo = request.POST.get("importo_preleva")
        bilancio = request.user.bilancio
        if not importo:
            messages.error(request, "Inserisci un importo da prelevare.")
        else:
            try:
                importo = float(importo)
                if importo <= 0:
                    messages.error(request, "L'importo deve essere positivo.")
                elif importo > bilancio:
                    messages.error(request, "Non puoi prelevare più del tuo bilancio.")
                else:
                    request.user.bilancio -= importo
                    request.user.save()
                    messages.success(request, f"Prelievo effettuato: -{importo:.2f} €")
            except ValueError:
                messages.error(request, "Importo non valido.")
    return redirect('gestisci_bilancio')