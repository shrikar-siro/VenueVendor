from django import forms

class SetupForm(forms.Form):
    is_librarian = forms.BooleanField(label = "Are you a librarian?", required = False)

