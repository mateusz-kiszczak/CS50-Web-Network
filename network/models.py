from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    pass

class Post(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    body = models.CharField(max_length=1000, default="", blank=False, null=False)
    date = models.DateTimeField(default=timezone.now, blank=False, null=False)

class Follower(models.Model):
    follower = models.ForeignKey(User, default="", on_delete=models.CASCADE, related_name="followers")
    following = models.ForeignKey(User,default="", on_delete=models.CASCADE, blank=True, null=True, related_name="followings")

class Like(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="likes")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")