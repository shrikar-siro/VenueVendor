from django import forms
from .models import Profile, Item, Collection, CustomUser, RatingAndComment
from django.db.models import Q

class SetupForm(forms.Form):
    is_librarian = forms.BooleanField(label = "Are you a librarian?", required = False)


class userForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'f_name', 'l_name', 'phone_number']

class ProfilePictureForm(forms.ModelForm):
    # picture = forms.ImageField(label="Profile Picture", required=True)
    class Meta:
        model = Profile
        fields = ['profile_pic',]

class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['title', 'description', 'location', 'image']

    def clean_title(self):
        # get the title of the item in the form.
        title = self.cleaned_data['title']
        # filter the item list by the title - for new items, the item won't be there.
        # for current items, there would be 1 item.
        item_list = Item.objects.filter(title__iexact=title)
        # for current items then, we can take the current instance's identifier
        # and exclude it from the item list.
        # so now, when editing the item, that item doesn't show up.
        if self.instance and self.instance.identifier:
            item_list = item_list.exclude(identifier=self.instance.identifier)

        # for new items, the item list would be null, and for old items, the item list would also be null (for creating and editing respectively)
        # specifically for creating, the item list would only exist if the title matched an already created item.
        if item_list.exists():
            raise forms.ValidationError("This item is already in use.")
        return title

class CollectionForm(forms.ModelForm):

    # rewrite the way we make collection items displayed on the form.
    items = forms.ModelMultipleChoiceField(
        queryset = Item.objects.filter(Q(isInPrivateCollection=False)),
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

class EditCollectionForm(forms.ModelForm):
    items = forms.ModelMultipleChoiceField(
        queryset = Item.objects.none(),
        widget = forms.CheckboxSelectMultiple,
        required = False
    )
    access_list = forms.ModelMultipleChoiceField(
        queryset=CustomUser.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    class Meta:
        model = Collection
        fields = ['title', 'description', 'items', 'is_public', 'access_list']

    # define the item list dynamically - it should contain items not in a private collection AND
    # items already in the collection.
    def __init__(self, *args, **kwargs):
        # get the collection parameter (would be named collection)
        collection = kwargs.pop('collection', None)
        super().__init__(*args, **kwargs)
        if collection:
            # change the queryset property of items (defined above) to be filtered according to the collection.
            self.fields['items'].queryset = Item.objects.filter((Q(isInPrivateCollection=False) & ~Q(collections=collection)) | Q(collections=collection))


class RatingsAndCommentsForm(forms.ModelForm):
    class Meta:
        model = RatingAndComment
        fields = ['rating', 'comment']