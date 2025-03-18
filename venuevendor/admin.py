from django.contrib import admin
from venuevendor.models import Item, Item_Image, Profile
from django.contrib.auth import get_user_model

# Register your models here.

CustomUser = get_user_model()

admin.site.register(CustomUser)
admin.site.register(Item)
admin.site.register(Item_Image)
admin.site.register(Profile)