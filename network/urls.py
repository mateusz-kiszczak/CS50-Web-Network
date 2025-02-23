from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"), 
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("user/<int:user_id>", views.user_view, name="user_view"),
    path("following", views.following, name="following"),
    path("api/following_posts", views.following_posts, name="following_posts"), # GET following posts
    path("api/follow", views.follow, name="follow"), # POST follower
    path("api/posts", views.posts, name="posts"), # GET posts
    path("api/user_posts/<int:user_id>", views.user_posts, name="user_posts"), # GET posts for url "user/<int:user_id>"
    path("api/new_post", views.new_post, name="new_post"), # POST new post
    path("api/edit_post", views.edit_post, name="edit_post"), # UPDATE edit post
    path("api/like", views.like, name="like"), # POST follower
    
]
