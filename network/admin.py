from django.contrib import admin

from .models import User, Post, Follower


# Register your models here.
class UserAdmin(admin.ModelAdmin):
    list_display = ("id", "username", "email", "password")

class PostAdmin(admin.ModelAdmin):
    list_display = [field.name for field in Post._meta.fields]

class FollowerAdmin(admin.ModelAdmin):
    list_display = [field.name for field in Follower._meta.fields]


admin.site.register(User, UserAdmin)
admin.site.register(Post, PostAdmin)
admin.site.register(Follower, FollowerAdmin)
