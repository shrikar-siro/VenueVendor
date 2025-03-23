from django import forms
from .models import Profile, Item

class SetupForm(forms.Form):
    is_librarian = forms.BooleanField(label = "Are you a librarian?", required = False)

class ProfilePictureForm(forms.ModelForm):
    # picture = forms.ImageField(label="Profile Picture", required=True)
    class Meta:
        model = Profile
        fields = ['profile_pic',]

class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['title', 'description', 'location', 'image']

