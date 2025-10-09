from django.urls import path
from .views import (
    PostListCreateView,
    PostDetailView,
    CommentCreateView,
    LikeToggleView, AllPostsView,
)

urlpatterns = [
    path("", PostListCreateView.as_view(), name="post_list_create"),
    path("<uuid:pk>/", PostDetailView.as_view(), name="post_detail"),
    path("<uuid:post_id>/comment/", CommentCreateView.as_view(), name="comment_create"),
    path("<uuid:post_id>/like/", LikeToggleView.as_view(), name="like_toggle"),
    path("all/", AllPostsView.as_view(), name="all_posts"),
]
