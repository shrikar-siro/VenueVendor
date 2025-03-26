from django.db import models
import uuid
from django.contrib import admin
from django.contrib.auth.models import AbstractUser
from django.utils.timezone import now
from django.conf import settings
import os
# Create your models here.

#we create the item,, which will have a user as a possible foreign key (mainly)
#key things in item: 
#item title, item identifier, item status (available, unavailable), location (which library its a part of), description, images, 
#ratings/comments, and collections its a part of. 

from django.db import models
from django.contrib.auth.models import AbstractUser


# Create your models here.
class CustomUser(AbstractUser):
    username = models.CharField(max_length=100)
    email = models.EmailField(max_length=100, unique=True)
    password = models.CharField(max_length=128)
    is_librarian = models.BooleanField(default=False)
    has_setup = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ["username"]


class Item(models.Model):
    AVL = 'AVL'
    UNAVL = 'UNAVL'
    
    STATUS = [
        (AVL, 'Available'),
        (UNAVL, 'Unavailable')
    ]

    title = models.CharField(max_length=100)
    identifier = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    status = models.CharField(max_length=50, choices = STATUS)
    description = models.TextField(max_length=200)
    pub_date = models.DateTimeField("Date Published", default=now)
    lender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=False, related_name="lender")
    borrower = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name= "borrower")
    location = models.CharField(max_length=150, null=True)
    image = models.ImageField(null=False, blank=True, upload_to="media/ItemImages")
    

    @admin.display(
        ordering='title'
    )
    def __str__(self):
        return self.title

    def sanitized_image_url(self):
        if self.image and self.image.url.startswith("https//"):
            return self.image.url.replace("https//", "https://")
        return self.image.url

    # def getItemImage(self):
    #     if self.item_image and self.item_image.image:
    #         return self.item_image.image.url
    #     else:
    #         return f"https://{os.environ.get('AWS_S3_CUSTOM_DOMAIN')}/media/ItemImages/placeholder-image.jpg"
# class ItemImage(models.Model):
#     image = models.ImageField(null=True, blank=True, upload_to="ItemImages")
#     item = models.OneToOneField("Item", max_length=100, on_delete=models.CASCADE, related_name="item_image")
#
#     def get_image_url(self):
#         if self.image:
#             url = self.image.url
#             # Ensure the colon is always added after https
#             if url.startswith("https//"):
#                 url = url.replace("https//", "https://")
#             return url
#         return "https://via.placeholder.com/150"
    
class Profile(models.Model):
    id = models.BigAutoField(primary_key=True)
    profile_pic = models.ImageField(null=True, blank=True, upload_to="media/")
    user = models.OneToOneField(settings.AUTH_USER_MODEL, max_length=100, on_delete=models.CASCADE)

    def __str__(self):
        return self.user.username


#collection model.

class Collection(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField(max_length=200)
    pub_date = models.DateTimeField("Date Published", default=now)
    items = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="collections")
    is_public = models.BooleanField(default=True)
    creator = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)





