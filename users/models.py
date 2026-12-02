from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True, verbose_name='Phone number')
    city = models.CharField(max_length=100, blank=True, verbose_name='City')

    def __str__(self):
        return f"User profile {self.user.username}"
