from django.contrib import admin
from venuevendor.models import Item, ItemImage, Profile
from django.contrib.auth import get_user_model

# Register your models here.

CustomUser = get_user_model()

admin.site.register(CustomUser)
admin.site.register(Item)
admin.site.register(ItemImage)
admin.site.register(Profile)