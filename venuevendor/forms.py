from django import forms
from .models import Profile

class SetupForm(forms.Form):
    is_librarian = forms.BooleanField(label = "Are you a librarian?", required = False)

class ProfilePictureForm(forms.ModelForm):
    # picture = forms.ImageField(label="Profile Picture", required=True)
    class Meta:
        model = Profile
        fields = ['profile_pic',]

