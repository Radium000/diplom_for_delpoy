from django.urls import path

from apps.comments.views import (
    CommentCreateView,
    CommentDeleteView,
    CommentLikeView,
    CommentListByContentView,
)

urlpatterns = [
    path("", CommentCreateView.as_view(), name="comment-create"),
    path(
        "content/<int:content_id>/",
        CommentListByContentView.as_view(),
        name="comment-list-by-content",
    ),
    path("<int:pk>/", CommentDeleteView.as_view(), name="comment-delete"),
    path("<int:comment_id>/like/", CommentLikeView.as_view(), name="comment-like"),
]
