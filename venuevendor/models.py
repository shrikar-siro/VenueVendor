from django.db import models
import uuid
from django.contrib import admin
from django.contrib.auth.models import AbstractUser
from django.utils.timezone import now
from django.conf import settings
import os
from datetime import datetime
# Create your models here.

#we create the item,, which will have a user as a possible foreign key (mainly)
#key things in item: 
#item title, item identifier, item status (available, unavailable), location (which library its a part of), description, images, 
#ratings/comments, and collections its a part of. 

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator


# Create your models here.
class CustomUser(AbstractUser):
    username = models.CharField(max_length=100)
    f_name = models.CharField(max_length=100, blank=True, null=True)
    l_name = models.CharField(max_length=100, blank=True, null=True)
    phone_number = models.CharField(max_length=10, validators=[RegexValidator(regex=r'^\d{10}$')], blank=True, null=True)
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
    borrower = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name= "reserved_items")
    location = models.CharField(max_length=150, null=True)
    image = models.ImageField(null=False, blank=True, upload_to="media/ItemImages")
    isInPrivateCollection = models.BooleanField(default=False)
    

    @admin.display(
        ordering='title'
    )
    def __str__(self):
        return self.title

    def sanitized_image_url(self):
        if self.image and self.image.url.startswith("https//"):
            return self.image.url.replace("https//", "https://")
        return self.image.url
    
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
    items = models.ManyToManyField(Item, blank=True, related_name="collections")
    is_public = models.BooleanField(default=True)
    creator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    access_list = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name="accessible_collections")

    def delete(self, *args, **kwargs):
        # clear the many to many relationships before deleting the collection.
        for item in self.items.all():
            item.isInPrivateCollection = False
            item.save()
        self.items.clear()
        super().delete(*args, **kwargs)



class AccessRequest(models.Model):
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="access_requests")
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE)
    collection_creator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pending_accesses")
    seen = models.BooleanField(default=False)
    approved = models.BooleanField(null = True, default = None)

REASON_CHOICES = (
    ("Conference", "Conference"),
    ("Study", "Study"),
    )

TIME_CHOICES = (
    ("2 PM", "2:30 PM"),
    ("2:30 PM", "3 PM"),
    ("3 PM", "3 PM"),
    ("3:30 PM", "3:30 PM"),
    ("4 PM", "4 PM"),
    ("4:30 PM", "4:30 PM"),
    ("5 PM", "5 PM"),
    ("5:30 PM", "5:30 PM"),
    ("6 PM", "6 PM"),
    ("6:30 PM", "6:30 PM"),
    ("7 PM", "7 PM"),
    ("7:30 PM", "7:30 PM"),
    ("7:30 PM", "8 PM"),
    ("8 PM", "8:30 PM"),
    ("8:30 PM", "9 PM"),
)

class Reservation(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, null=True, blank=True, related_name="reservations")
    reason = models.CharField(max_length=50, choices=REASON_CHOICES, default="Conference")
    item = models.ForeignKey(Item, on_delete=models.CASCADE, null=True, blank=True, related_name="reservations")
    day = models.DateField(default=datetime.now)
    time = models.CharField(max_length=10, choices=TIME_CHOICES, default="3 PM")
    time_ordered = models.DateTimeField(default=datetime.now, blank=True)
    approved = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.user.username} | day: {self.day} | time: {self.time}"

class ReserveRequest(models.Model):
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reserve_requests")
    reservation = models.OneToOneField(Reservation, on_delete=models.CASCADE, null=True, blank=True)
    seen = models.BooleanField(default=False)
    approved = models.BooleanField(null=True, blank=True)
    item_title = models.CharField(max_length=255, blank=True, null=True)
    reason_text = models.TextField(blank=True, null=True)
    reserved_time = models.CharField(max_length=20, blank=True, null=True)
    time_ordered = models.DateTimeField(blank=True, null=True)


class RatingAndComment(models.Model):
    item = models.ForeignKey('Item', on_delete=models.CASCADE, related_name='RatingsAndComments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='RatingsAndComments')
    rating = models.IntegerField(default=1, choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField(max_length=1000, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Rating {self.rating} for {self.item} by {self.user}, who commented: {self.comment if self.comment else "No comment"}'


