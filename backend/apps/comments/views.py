from collections import defaultdict

from django.shortcuts import get_object_or_404
from django.db.models import Count
from rest_framework import generics
from rest_framework.permissions import BasePermission
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from apps.catalog.models import ContentItem
from apps.comments.models import Comment, CommentLike
from apps.comments.serializers import CommentCreateSerializer, CommentTreeSerializer
from apps.notifications.services import create_comment_reply_notification
from apps.users.models import User
from backend.pagination import DefaultPageNumberPagination


class IsCommentAuthorOrAdmin(BasePermission):
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False

        is_admin = (
            request.user.role == User.ROLE_ADMIN
            or request.user.is_staff
            or request.user.is_superuser
        )
        return obj.user_id == request.user.id or is_admin


class CommentCreateView(generics.CreateAPIView):
    serializer_class = CommentCreateSerializer
    permission_classes = (IsAuthenticated,)

    def perform_create(self, serializer):
        comment = serializer.save()
        parent = comment.parent
        if parent is None:
            return
        if parent.user_id == self.request.user.id:
            return
        create_comment_reply_notification(
            user=parent.user,
            actor_user=self.request.user,
            content=comment.content,
            comment_id=comment.id,
        )


class CommentListByContentView(generics.GenericAPIView):
    serializer_class = CommentTreeSerializer
    permission_classes = (AllowAny,)
    pagination_class = DefaultPageNumberPagination

    def get(self, request, content_id: int):
        get_object_or_404(ContentItem, id=content_id)
        comments = list(
            Comment.objects.filter(content_id=content_id)
            .select_related("user", "user__profile", "content", "parent")
            .order_by("created_at")
        )

        comment_ids = [comment.id for comment in comments]
        likes_count_map = {
            row["comment_id"]: row["likes_count"]
            for row in CommentLike.objects.filter(comment_id__in=comment_ids)
            .values("comment_id")
            .annotate(likes_count=Count("id"))
        }

        liked_comment_ids = set()
        if request.user.is_authenticated and comment_ids:
            liked_comment_ids = set(
                CommentLike.objects.filter(
                    user=request.user,
                    comment_id__in=comment_ids,
                ).values_list("comment_id", flat=True)
            )

        children_map = defaultdict(list)
        root_comments = []
        for comment in comments:
            if comment.parent_id is None:
                root_comments.append(comment)
            else:
                children_map[comment.parent_id].append(comment)

        page = self.paginate_queryset(root_comments)
        serializer = self.get_serializer(
            page if page is not None else root_comments,
            many=True,
            context={
                "request": request,
                "children_map": dict(children_map),
                "likes_count_map": likes_count_map,
                "liked_comment_ids": liked_comment_ids,
            },
        )
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)


class CommentDeleteView(generics.DestroyAPIView):
    queryset = Comment.objects.all()
    serializer_class = CommentTreeSerializer
    permission_classes = (IsAuthenticated, IsCommentAuthorOrAdmin)


class CommentLikeView(generics.GenericAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = CommentTreeSerializer

    def post(self, request, comment_id: int):
        comment = get_object_or_404(Comment, id=comment_id)
        CommentLike.objects.get_or_create(user=request.user, comment=comment)
        return Response(status=status.HTTP_201_CREATED)

    def delete(self, request, comment_id: int):
        comment = get_object_or_404(Comment, id=comment_id)
        CommentLike.objects.filter(user=request.user, comment=comment).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
