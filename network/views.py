from django import forms

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.db.models import Count
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt

from .models import User, Post, Follower, Like


#
# Form Classes
#

class NewPost(forms.Form):
    body = forms.CharField(
        label="New Post",
        min_length=3,
        max_length=1000,
        widget=forms.Textarea(attrs={
            "placeholder": "Write a Post",
        }),
        error_messages={ 
            "required": "Post must not be EMPTY.",
            "min_length": "Post must be at least 3 characters long.",
            "max_length": "Post can NOT be longer than 1000 characters long.",
        }
    )


#
# Views Functions
#

def index(request):
    return render(request, "network/index.html")

def following(request):
    return render(request, "network/following.html")

def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()

        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")


def user_view(request, user_id):
    # Get user details
    viewed_user = get_object_or_404(User, id=user_id)

    # Get user posts
    user_posts = Post.objects.filter(user=viewed_user).order_by("-date")

    # Check if relationship between follower nad following already exists.
    followers = None

    if request.user.is_authenticated:
        followers = Follower.objects.filter(follower=request.user, following=viewed_user)

    # Get number of followers
    followers_count = Follower.objects.filter(following=viewed_user).count()

    # Get number of followings
    followings_count = Follower.objects.filter(follower=viewed_user).count()

    return render(request, "network/user.html", {
        "viewed_user": viewed_user,
        "user_posts": user_posts,
        "followers": followers,
        "followers_count": followers_count,
        "followings_count": followings_count
    })


def posts(request):
    posts = Post.objects.annotate(likes_count=Count('likes')).order_by("-date").values("id", "body", "date", "user__id", "user__username", "likes_count")

    # Format date
    for post in posts:
        post["date"] = post["date"].strftime("%d %B %Y, %H:%M")
        post["is_own_post"] = (post["user__id"] == request.user.id)

    return JsonResponse(list(posts), safe=False)

def following_posts(request):
    user = request.user

    following_users = Follower.objects.filter(follower=user).values_list("following", flat=True)

    posts = Post.objects.filter(user__in=following_users).annotate(likes_count=Count('likes')).order_by("-date").values("id", "body", "date", "user__id", "user__username", "likes_count")

    # Format date
    for post in posts:
        post["date"] = post["date"].strftime("%d %B %Y, %H:%M")

    return JsonResponse(list(posts), safe=False)

def user_posts(request, user_id):
    posts = Post.objects.filter(user__id=user_id).annotate(likes_count=Count('likes')).order_by("-date").values("id", "body", "date", "user__id", "user__username", "likes_count")

    # Format date
    for post in posts:
        post["date"] = post["date"].strftime("%d %B %Y, %H:%M")
        post["is_own_post"] = (post["user__id"] == request.user.id)

    return JsonResponse(list(posts), safe=False)


@csrf_exempt
def new_post(request):
    if request.method == "POST":
        import json

        try:
            data = json.loads(request.body)
            post_body = data.get("postBody")
            post_author = request.user

            Post.objects.create(user=post_author, body=post_body)

            return JsonResponse({
                "post_added": True
            })
        except json.JSONDecodeError:
            return JsonResponse({
                "error": "Invalid JSON data"
            }, status=400)

       
@csrf_exempt
def edit_post(request):
    if request.method == "POST":
        import json

        try:
            data = json.loads(request.body)
            post_body = data.get("postBody")
            post_id = data.get("postId")

            # Update post
            post = Post.objects.get(id=post_id)
            post.body = post_body
            post.save()

            return JsonResponse({
                "post_edited": True,
                "new_body": post.body,
                "post_id": post_id
            })
        except json.JSONDecodeError:
            return JsonResponse({
                "error": "Invalid JSON data"
            }, status=400)


@csrf_exempt
def like(request):
    if request.method == "POST":
        import json

        try:
            data = json.loads(request.body)
            post_id = data.get("postId")

            like_user = request.user
            like_post = get_object_or_404(Post, id=post_id)

            # Check if user liked the post already
            is_liked = Like.objects.filter(user=like_user, post=like_post)

            # If already liked, remove relation from db
            if is_liked.exists():
                is_liked.delete()

                # Get number of likes (UPDATE)
                likes_count = Like.objects.filter(post=like_post).count()

                return JsonResponse({
                    "like": False,
                    "likes_count": likes_count
                })
            else:
                # Else add new relation
                Like.objects.create(user=like_user, post=like_post)

                # Get number of likes (UPDATE)
                likes_count = Like.objects.filter(post=like_post).count()

                return JsonResponse({
                    "like": True,
                    "likes_count": likes_count
                })
        except json.JSONDecodeError:
            return JsonResponse({
                "error": "Invalid JSON data"
            }, status=400)



@csrf_exempt
def follow(request):
    if request.method == "POST":
        import json

        try:
            data = json.loads(request.body)
            following_id_int = data.get("following")

            follower = request.user
            following = get_object_or_404(User, id=following_id_int)

            # Prevent from following itself
            if (follower == following):
                return JsonResponse({
                    "error": "You cannot follow yourself." 
                }, status=400)

            # Check if relationship between follower nad following already exists.
            followers = Follower.objects.filter(follower=follower, following=following)

            # If relation exists, delate the row (unfollow)
            if followers.exists():
                followers.delete()

                # Get number of followers (UPDATE)
                followers_count = Follower.objects.filter(following=following).count()

                return JsonResponse({
                    "follow": False,
                    "followers_count": followers_count
                })
            # Else add relationship
            else:
                post = Follower.objects.create(follower=follower, following=following)

                # Get number of followers (UPDATE)
                followers_count = Follower.objects.filter(following=following).count()

                return JsonResponse({
                    "follower": post.follower.username,
                    "following": post.following.username,
                    "follow": True,
                    "followers_count": followers_count
                })
        except json.JSONDecodeError:
            return JsonResponse({
                "error": "Invalid JSON data"
            }, status=400)