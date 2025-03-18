from allauth.account.adapter import DefaultAccountAdapter
from django.core.exceptions import ValidationError

class NoPasswordAdapter(DefaultAccountAdapter):
    def clean_password(self, password, user=None):
        raise ValidationError("You must log in using Google.")
