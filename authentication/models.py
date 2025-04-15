from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings


# Create your models here.
class CustomUser(AbstractUser):
    username = models.CharField(max_length=100)
    email = models.EmailField(max_length=100, unique=True)
    password = models.CharField(max_length=128)
    is_librarian = models.BooleanField(default=False)
    has_setup = models.BooleanField(default=False)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ["username"]

class Rating(models.Model):
    item = models.ForeignKey('Item', on_delete = models.CASCADE, related_name = 'ratings')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete = models.CASCADE, related_name = 'ratings')
    score = models.IntegerField(default = 1, choices = [(i, i) for i in range (1, 6)])
    created_at = models.DateTimeField(auto_now_add = True)
    updated_at = models.DateTimeField(auto_now = True)

    def __str__(self):
        return f'Rating {self.score} for {self.item} by {self.user}'
    
class Comment(models.Model):
    item = models.ForeignKey('Item', on_delete = models.CASCADE, related_name ='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete = models.CASCADE, related_name = 'comments')
    content = models.TextField(max_length = 1000)
    created_at = models.DateTimeField(auto_now_add = True)
    updated_at = models.DateTimeField(auto_now = True)

    def __str__(self):
        return f'Comment by {self.user} on {self.item}'