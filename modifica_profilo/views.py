from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.http import HttpResponseForbidden
from .forms import ModificaProfiloForm


@login_required
def modifica_profilo(request, username):
    if request.user.username != username:
        return HttpResponseForbidden("Accesso non consentito.")
    if request.method == "POST":
        form = ModificaProfiloForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            user = form.save()
            if form.cleaned_data.get('password'):
                update_session_auth_hash(request, user)
            return redirect('homepage')
    else:
        form = ModificaProfiloForm(instance=request.user)
    return render(request, 'modifica_profilo/modifica_profilo.html', {'form': form})