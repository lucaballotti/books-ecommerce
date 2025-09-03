from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.contrib.messages import get_messages

# Ottieni il modello User personalizzato
User = get_user_model()

class PrelevaBilancioTestCase(TestCase):
    def setUp(self):
        """Setup iniziale per ogni test"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            email='test@example.com'
        )
        # Assumendo che il modello CustomUser abbia il campo bilancio a 100
        self.user.bilancio = 100.0
        self.user.save()
        self.client.login(username='testuser', password='testpass123')
        self.url = reverse('preleva_bilancio')

    def test_preleva_bilancio_success(self):
        """Test prelievo con importo valido"""
        response = self.client.post(self.url, {'importo_preleva': '30.50'})
        # Verifica redirect
        self.assertRedirects(response, reverse('gestisci_bilancio'))
        # Verifica aggiornamento bilancio
        self.user.refresh_from_db()
        self.assertEqual(self.user.bilancio, 69.50)
        # Verifica messaggio di successo
        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), "Prelievo effettuato: -30.50 €")

    def test_preleva_bilancio_importo_vuoto(self):
        """Test con importo vuoto"""
        response = self.client.post(self.url, {'importo_preleva': ''})
        # Verifica che il bilancio non cambi
        self.user.refresh_from_db()
        self.assertEqual(self.user.bilancio, 100.0)
        # Verifica messaggio di errore
        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), "Inserisci un importo da prelevare.")

    def test_preleva_bilancio_importo_zero(self):
        """Test con importo zero"""
        response = self.client.post(self.url, {'importo_preleva': '0'})
        self.user.refresh_from_db()
        self.assertEqual(self.user.bilancio, 100.0)
        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), "L'importo deve essere positivo.")

    def test_preleva_bilancio_importo_negativo(self):
        """Test con importo negativo"""
        response = self.client.post(self.url, {'importo_preleva': '-50'})
        self.user.refresh_from_db()
        self.assertEqual(self.user.bilancio, 100.0)
        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), "L'importo deve essere positivo.")

    def test_preleva_bilancio_importo_superiore_al_bilancio(self):
        """Test con importo superiore al bilancio disponibile"""
        response = self.client.post(self.url, {'importo_preleva': '150'})
        self.user.refresh_from_db()
        self.assertEqual(self.user.bilancio, 100.0)
        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), "Non puoi prelevare più del tuo bilancio.")

    def test_preleva_bilancio_importo_non_valido(self):
        """Test con importo non numerico"""
        response = self.client.post(self.url, {'importo_preleva': 'abc'})
        self.user.refresh_from_db()
        self.assertEqual(self.user.bilancio, 100.0)
        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), "Importo non valido.")

    def test_preleva_bilancio_tutto_il_bilancio(self):
        """Test prelievo di tutto il bilancio disponibile"""
        response = self.client.post(self.url, {'importo_preleva': '100'})
        self.user.refresh_from_db()
        self.assertEqual(self.user.bilancio, 0.0)
        messages = list(get_messages(response.wsgi_request))
        self.assertEqual(len(messages), 1)
        self.assertEqual(str(messages[0]), "Prelievo effettuato: -100.00 €")

    def test_preleva_bilancio_get_request(self):
        """Test che GET request reindirizza senza modifiche"""
        response = self.client.get(self.url)
        self.user.refresh_from_db()
        self.assertEqual(self.user.bilancio, 100.0)
        self.assertRedirects(response, reverse('gestisci_bilancio'))