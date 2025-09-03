from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from catalogo.models import Book
from mie_vendite.models import Vendita

def acquisti(request):
    carrello = request.session.get("carrello", {})
    books = Book.objects.filter(id__in=carrello.keys())
    acquisti = []
    totale = 0
    for book in books:
        quantita = carrello.get(str(book.id)) or carrello.get(book.id) or 0
        prezzo_tot = book.prezzo * quantita
        acquisti.append({
            "book_id": book.id,
            "titolo": book.titolo,
            "quantita": quantita,
            "prezzo_singolo": book.prezzo,
            "prezzo_tot": prezzo_tot,
            "quantita_disponibile": book.quantita,
        })
        totale += prezzo_tot
    return render(request, "acquisti/acquisti.html", {
        "acquisti": acquisti, 
        "totale": totale,
        "bilancio_utente": request.user.bilancio if request.user.is_authenticated else 0
    })

def carrello_totale(request):
    carrello = request.session.get("carrello", {})
    return {"carrello_totale": sum(carrello.values())}

@login_required
def conferma_ordine(request):
    try:
        carrello = request.session.get("carrello", {})
        books = Book.objects.filter(id__in=carrello.keys())
        acquisti = []
        totale = 0
        for book in books:
            quantita = carrello.get(str(book.id)) or carrello.get(book.id) or 0
            prezzo_tot = book.prezzo * quantita
            acquisti.append({
                "titolo": book.titolo,
                "quantita": quantita,
                "prezzo_singolo": book.prezzo,
                "prezzo_tot": prezzo_tot,
            })
            totale += prezzo_tot
        # Controllo se l'utente ha abbastanza soldi nel bilancio
        if request.user.bilancio < totale:
            messages.error(request, f"Bilancio insufficiente! Hai €{request.user.bilancio:.2f} ma l'ordine costa €{totale:.2f}")
            return redirect('acquisti')
        # Se il bilancio è sufficiente, procedi con l'ordine
        for book in books:
            quantita = carrello.get(str(book.id)) or carrello.get(book.id) or 0
            if quantita > 0:
                book.quantita = max(book.quantita - quantita, 0)
                book.save()
                venditore = book.venditore
                if hasattr(venditore, 'user'):
                    venditore = venditore.user
                if hasattr(venditore, 'user_type') and venditore.user_type == 'fornitore':
                    # Aggiungi i soldi al bilancio del venditore (solo per questo libro)
                    guadagno = book.prezzo * quantita
                    venditore.bilancio += guadagno
                    venditore.save()
                    # Cerca una vendita già esistente per questo venditore e libro
                    vendita, created = Vendita.objects.get_or_create(
                        venditore=venditore,
                        libro=book,
                        defaults={
                            'quantita': quantita,
                            'prezzo_singolo': book.prezzo
                        }
                    )
                    if not created:
                        # Se esiste già, aggiorna la quantità e il prezzo_singolo (se vuoi tenerlo aggiornato)
                        vendita.quantita += quantita
                        vendita.prezzo_singolo = book.prezzo  # opzionale: aggiorna il prezzo
                        vendita.save()        
        # Riduce il bilancio dell'utente
        request.user.bilancio -= totale
        request.user.save()
        # Componi l'email da mandare 
        message = "Grazie per il tuo ordine!\n\nRiepilogo acquisti:\n"
        for item in acquisti:
            message += (
                f"- {item['titolo']} x{item['quantita']} "
                f"(€{item['prezzo_singolo']:.2f} cad) = €{item['prezzo_tot']:.2f}\n"
            )
        message += f"\nTotale ordine: €{totale:.2f}\n"
        message += f"Bilancio rimanente: €{request.user.bilancio:.2f}\n"
        send_mail(
            subject="Conferma ordine Libreria Ballotti",
            message=message,
            from_email=None,
            recipient_list=[request.user.email],
            fail_silently=False,
        )
        request.session["carrello"] = {}
        messages.success(request, "Ordine eseguito con successo! Riceverai un'email con il riepilogo dell'ordine")
    except Exception:
        messages.error(request, "Sfortunatamente l'ordine non ha avuto successo, riprovare")
    return redirect('catalogo')