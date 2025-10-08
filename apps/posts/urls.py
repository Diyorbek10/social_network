from django.urls import path
from .views import (
    PostListCreateView,
    PostDetailView,
    CommentCreateView,
    LikeToggleView,
)

urlpatterns = [
    path("", PostListCreateView.as_view(), name="post_list_create"),
    path("<int:pk>/", PostDetailView.as_view(), name="post_detail"),
    path("<int:post_id>/comment/", CommentCreateView.as_view(), name="comment_create"),
    path("<int:post_id>/like/", LikeToggleView.as_view(), name="like_toggle"),
]
