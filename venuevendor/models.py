from django.db import models
from authentication.models import CustomUser
import uuid
from django.contrib import admin
from django.contrib.auth.models import AbstractUser
# Create your models here.

#we create the item,, which will have a user as a possible foreign key (mainly)
#key things in item: 
#item title, item identifier, item status (available, unavailable), location (which library its a part of), description, images, 
#ratings/comments, and collections its a part of. 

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
    lender = models.ForeignKey(AbstractUser, on_delete=models.CASCADE, null=False, related_name="lender")
    borrower = models.ForeignKey(AbstractUser, on_delete=models.SET_NULL, null=True, related_name= "borrower")
    location = models.CharField(max_length=150, null=True)
    #uploading images here for now because S3 is not setup yet.
    image = models.ImageField(null=True, editable=True, upload_to='images/')
    #still to add: location, collections, ratings, and comments

    @admin.display(
        ordering='title',
        boolean=True,
    )

    def __str__(self):
        return self.title



