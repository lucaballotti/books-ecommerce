from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.http import HttpResponse
from unittest.mock import Mock, patch
from .views import catalogo

# Ottieni il modello utente corretto (CustomUser)
User = get_user_model()

class CatalogoViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass')
        
    #questo patch serve a mockare le classi Book e ListaAttesa, ovvero che durante il test 
    #non verranno usati i modelli reali, ma verranno usati degli oggetti finti per non toccare il database 
    @patch('catalogo.views.Book')
    @patch('catalogo.views.ListaAttesa')
    def test_catalogo_authenticated_user(self, mock_lista_attesa, mock_book):
        #crea un oggetto mock che simulerà il queryset di Book
        mock_books = Mock()
        #definisce che quando nella view verrà chiamato Book.objects.exclude(...), il risultato sarà mock_books (il queryset finto).
        mock_book.objects.exclude.return_value = mock_books
        #permette il method chaining sul queryset finto: se la view chiamerà .filter(...) più volte, continuerà a ricevere mock_books
        mock_books.filter.return_value = mock_books
        # Mock che simula la lista d'attesa restituendo [1, 2, 3]
        mock_lista_attesa.objects.filter.return_value.values_list.return_value = [1, 2, 3]
        self.client.login(username='testuser', password='testpass') 
        #Mocka il render, per non caricare davvero il template. È utile perché vogliamo testare la logica e le chiamate ai model, non il rendering del template
        with patch('catalogo.views.render') as mock_render:
            #la view restituirà un HttpResponse reale invece di un oggetto finto per evitare errori con i middleware
            mock_render.return_value = HttpResponse("test content")  
            #Simula una richiesta GET a /catalogo/ da parte di un utente autenticato
            response = self.client.get('/catalogo/') 
            #Verifica che, essendo l'utente autenticato, la view abbia escluso i libri del venditore loggato
            mock_book.objects.exclude.assert_called_once()
            mock_lista_attesa.objects.filter.assert_called_once()
            
    @patch('catalogo.views.Book')
    def test_catalogo_unauthenticated_user(self, mock_book):
        #crea un oggetto mock che simulerà il queryset di Book
        mock_books = Mock()
        #definisce che quando la view chiamerà Book.objects.all(), verrà restituito mock_books (un queryset finto)
        mock_book.objects.all.return_value = mock_books
        #permette il method chaining sul queryset finto: se la view chiamerà .filter(...) più volte, continuerà a ricevere mock_books
        mock_books.filter.return_value = mock_books
        #mocka il render, per non caricare davvero il template. È utile perché vogliamo testare la logica e le chiamate ai model, non il rendering del template
        with patch('catalogo.views.render') as mock_render:
            #la view restituirà un HttpResponse reale invece di un oggetto finto per evitare errori con i middleware
            mock_render.return_value = HttpResponse("test content")
            # Simula una richiesta GET a /catalogo/ da parte di un utente NON autenticato
            response = self.client.get('/catalogo/') 
            # Verifica che sia stata chiamata Book.objects.all(), cioè che la view abbia mostrato tutti i libri (nessuna esclusione)
            mock_book.objects.all.assert_called_once()
        
    @patch('catalogo.views.Book')
    def test_catalogo_price_filtering(self, mock_book):
        #crea un oggetto mock che simulerà il queryset di Book
        mock_books = Mock()
        #definisce che quando la view chiamerà Book.objects.all(), verrà restituito mock_books (un queryset finto)
        mock_book.objects.all.return_value = mock_books
        #permette il method chaining sul queryset finto: se la view chiamerà .filter(...) più volte, continuerà a ricevere mock_books
        mock_books.filter.return_value = mock_books
        # Mocka la funzione render per non caricare davvero il template
        with patch('catalogo.views.render') as mock_render:
            # La view restituirà un HttpResponse reale invece di un oggetto finto per evitare errori con i middleware
            mock_render.return_value = HttpResponse("test content")
            # Simula una richiesta GET con querystring che filtra per prezzo minimo e massimo
            response = self.client.get('/catalogo/?prezzo_min=10.5&prezzo_max=50.0')
            # Verifica che siano stati applicati due filtri:
            # 1) prezzo >= 10.5
            # 2) prezzo <= 50.0
            self.assertEqual(mock_books.filter.call_count, 2, "La view non ha applicato entrambi i filtri di prezzo (minimo e massimo)")

    @patch('catalogo.views.Book')
    def test_catalogo_category_author_filtering(self, mock_book):
        mock_books = Mock()
        mock_book.objects.all.return_value = mock_books
        mock_books.filter.return_value = mock_books
        with patch('catalogo.views.render') as mock_render:
            mock_render.return_value = HttpResponse("test content")
            # Simula una richiesta GET con querystring che filtra per categoria e autore
            response = self.client.get('/catalogo/?categoria=fiction&autore=test_author')  
            # Verifica che siano stati applicati due filtri:
            # 1) categoria = fiction
            # 2) autore = test_author
            self.assertEqual(mock_books.filter.call_count, 2,  "La view non ha applicato entrambi i filtri (categoria e autore)")
            
    @patch('catalogo.views.Book')
    def test_catalogo_invalid_price_values(self, mock_book):
        mock_books = Mock()
        mock_book.objects.all.return_value = mock_books
        mock_books.filter.return_value = mock_books
        with patch('catalogo.views.render') as mock_render:
            mock_render.return_value = HttpResponse("test content")
            # Simula una richiesta get invalida (passo dei parametri non validi)
            response = self.client.get('/catalogo/?prezzo_min=invalid&prezzo_max=also_invalid') 
            #Non dovrebbe crashare e dovrebbe gestire ValueError
            self.assertIsNotNone(response, "La view non ha gestito correttamente valori di prezzo non validi (prezzo_min/prezzo_max).")
            
    @patch('catalogo.views.Book')
    def test_catalogo_session_carrello(self, mock_book):
        mock_books = Mock()
        mock_book.objects.all.return_value = mock_books
        mock_books.filter.return_value = mock_books
        # Set up della sessione con il carrello
        # Recupera la sessione del client di test
        session = self.client.session
        # Inserisce un carrello finto con 2 copie del "libro1" e una copia del "libro2"
        session['carrello'] = {'libro1': 2, 'libro2': 1}
        session.save()  # salva la sessione aggiornata
        # Mock del render per non caricare davvero il template
        with patch('catalogo.views.render') as mock_render:
            mock_render.return_value = HttpResponse("test content") # la view restituirà un HttpResponse reale
            # Simula la richiesta GET alla pagina del catalogo
            response = self.client.get('/catalogo/')
            # Controlla che la view abbia chiamato una sola volta render()
            mock_render.assert_called_once()
            # Estrae gli argomenti con cui è stato chiamato render:
            # call_args[0] = (request, template_name, context)
            call_args = mock_render.call_args[0]
            context = call_args[2] 
            # Verifica che nel contesto ci sia la chiave 'carrello'
            self.assertIn('carrello', context)
            # Verifica che il carrello nel contesto sia esattamente quello che abbiamo messo in sessione
            self.assertEqual(context['carrello'], {'libro1': 2, 'libro2': 1}, "Il carrello non contiene i libri o le quantità attese nel carrello")
            
    @patch('catalogo.views.Book')
    @patch('catalogo.views.ListaAttesa')
    def test_catalogo_response_structure(self, mock_lista_attesa, mock_book):
        mock_books = Mock()
        mock_book.objects.all.return_value = mock_books
        mock_books.filter.return_value = mock_books
        mock_lista_attesa.objects.filter.return_value.values_list.return_value = []
        #Mock del render
        with patch('catalogo.views.render') as mock_render:
            mock_render.return_value = HttpResponse("test content") # evita di caricare un template reale
            # Simula una richiesta GET alla pagina del catalogo
            response = self.client.get('/catalogo/')
            # La view deve aver chiamato render una sola volta
            mock_render.assert_called_once()
            # Estrae gli argomenti con cui è stato chiamato render:
            # call_args[0] = (request, template_name, context)
            call_args = mock_render.call_args[0]
            # Verifica che il template usato sia quello corretto
            self.assertEqual(call_args[1], 'catalogo/catalogo.html', "La view non ha usato il template atteso 'catalogo/catalogo.html'")
            # Estrae il dizionario di contesto passato al template
            context = call_args[2]
            # Verifica che nel contesto siano presenti le chiavi fondamentali:
            # - 'books' (lista dei libri da mostrare)
            # - 'carrello' (eventuale carrello utente in sessione)
            # - 'libri_in_attesa' (lista di ID dei libri in lista d'attesa)
            self.assertIn('books', context, "Il contesto non contiene la chiave 'books'")
            self.assertIn('carrello', context, "Il contesto non contiene la chiave 'carrello'")
            self.assertIn('libri_in_attesa', context, "Il contesto non contiene la chiave 'libri_in_attesa'")
