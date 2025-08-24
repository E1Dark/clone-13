from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    phone = forms.CharField(max_length=20, required=True, label="Телефон")

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ("username", "email", "phone", "password1", "password2")
