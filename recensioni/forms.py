from django import forms
from .models import Recensione

class RecensioneForm(forms.ModelForm):
    class Meta:
        model = Recensione
        fields = ['valutazione', 'commento']
        widgets = {
            'valutazione': forms.HiddenInput(),
            'commento': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Scrivi qui il tuo commento (opzionale)...'
            })
        }