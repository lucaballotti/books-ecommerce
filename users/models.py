from django.contrib.auth.models import AbstractUser
from django.db import models
import os

def profile_picture_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f'{instance.username}.{ext}'
    return os.path.join('profile_pics', 'users', filename)

class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = (
        ('cliente', 'Cliente'),
        ('fornitore', 'Fornitore'),
    )
    email = models.EmailField(unique=True)
    profile_picture = models.ImageField(upload_to=profile_picture_path, null=True, blank=True)
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='cliente')
    bilancio = models.FloatField(default=0)
    
    def __str__(self):
        return self.username
