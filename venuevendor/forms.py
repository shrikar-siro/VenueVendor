from django import forms
from .models import Profile, Item, Collection, CustomUser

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

class CollectionForm(forms.ModelForm):

    # rewrite the way we make collection items displayed on the form.
    items = forms.ModelMultipleChoiceField(
        queryset = Item.objects.filter(isInPrivateCollection = False),
        widget = forms.CheckboxSelectMultiple,
        required = False
    )
    access_list = forms.ModelMultipleChoiceField(
        queryset = CustomUser.objects.all(),
        widget = forms.CheckboxSelectMultiple,
        required = False
    )
    class Meta:
        model = Collection
        fields = ['title', 'description', 'items', 'is_public', 'access_list']
        # widgets = {
        #     'items': forms.SelectMultiple(attrs={'class': 'form-select'}),
        # }

