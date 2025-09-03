from django import forms
from .models import CustomUser
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.forms import AuthenticationForm

class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    profile_picture = forms.ImageField(required=True)
    user_type = forms.ChoiceField(choices=CustomUser.USER_TYPE_CHOICES)

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'profile_picture', 'user_type', 'password1', 'password2')

class LoginForm(AuthenticationForm):
    error_messages = {
        'invalid_login': ("Username o password non corretti. Controlla di averli inseriti correttamente."),
        'inactive': ("Questo account è inattivo."),
    }