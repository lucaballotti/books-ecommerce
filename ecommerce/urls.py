"""
URL configuration for ecommerce project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.conf import settings
from django.contrib.auth.views import LogoutView
from django.conf.urls.static import static
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('homepage.urls')),
    path('homepage/', include('homepage.urls')),
    path('acquisti/', include('acquisti.urls')),
    path('catalogo/', include('catalogo.urls')),
    path('contatti/', include('contatti.urls')),
    path('users/', include('users.urls')),
    path('lista_attesa/', include('lista_attesa.urls')),        
    path('inserisci_annuncio/', include('inserisci_annuncio.urls')), 
    path('miei_annunci/', include('miei_annunci.urls')),
    path('mie_vendite/', include('mie_vendite.urls')),
    path('modifica_profilo/<str:username>/', include('modifica_profilo.urls')),    
    path('gestisci_bilancio/', include('gestisci_bilancio.urls')),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('filtraggio/', include('filtraggio.urls')),
    path('recensioni/', include('recensioni.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
