from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, OpenApiTypes, extend_schema
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.serializers import ValidationError

from apps.catalog.models import ContentItem
from apps.library.models import UserItem
from apps.library.serializers import (
    MyLibraryContentStateSerializer,
    UserItemCreateSerializer,
    UserItemListSerializer,
    UserItemRatingUpdateSerializer,
    UserItemStatusUpdateSerializer,
)
from apps.library.services import recalculate_content_rating
from apps.friends.services import friendship_exists, get_friend_user_ids
from apps.notifications.services import create_friend_library_add_notification
from backend.pagination import DefaultPageNumberPagination


class UserItemCreateView(generics.CreateAPIView):
    serializer_class = UserItemCreateSerializer
    permission_classes = (IsAuthenticated,)

    def create(self, request, *args, **kwargs):
        content_id = request.data.get('content_id')
        if content_id is not None:
            existing_item = UserItem.objects.filter(
                user=request.user,
                content_id=content_id,
            ).select_related('content').first()
            if existing_item is not None:
                return Response(
                    {
                        'code': 'ALREADY_IN_LIBRARY',
                        'detail': 'Item already exists in user library.',
                        'item': UserItemListSerializer(existing_item).data,
                    },
                    status=status.HTTP_409_CONFLICT,
                )
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        item = serializer.save()
        if item.visibility != UserItem.VISIBILITY_PUBLIC:
            return
        friend_ids = get_friend_user_ids(user=self.request.user)
        if not friend_ids:
            return
        user_model = get_user_model()
        for friend in user_model.objects.filter(id__in=friend_ids):
            create_friend_library_add_notification(
                user=friend,
                actor_user=self.request.user,
                content=item.content,
                user_item_id=item.id,
            )


class UserItemStatusUpdateView(generics.UpdateAPIView):
    serializer_class = UserItemStatusUpdateSerializer
    permission_classes = (IsAuthenticated,)
    http_method_names = ['patch']

    def get_queryset(self):
        return UserItem.objects.filter(user=self.request.user)


class UserItemRatingUpdateView(generics.UpdateAPIView):
    serializer_class = UserItemRatingUpdateSerializer
    permission_classes = (IsAuthenticated,)
    http_method_names = ['patch']

    def get_queryset(self):
        return UserItem.objects.filter(user=self.request.user)


class UserItemDeleteView(generics.DestroyAPIView):
    serializer_class = UserItemListSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return UserItem.objects.filter(user=self.request.user)

    def perform_destroy(self, instance):
        content = instance.content
        instance.delete()
        recalculate_content_rating(content=content)


class UserPublicLibraryView(generics.ListAPIView):
    serializer_class = UserItemListSerializer
    permission_classes = (AllowAny,)
    pagination_class = DefaultPageNumberPagination

    def get_owner(self):
        user_model = get_user_model()
        return get_object_or_404(user_model, id=self.kwargs['user_id'])

    def get_queryset(self):
        owner = self.get_owner()
        viewer = self.request.user
        is_owner = viewer.is_authenticated and viewer.id == owner.id
        is_friend = (
            viewer.is_authenticated
            and not is_owner
            and friendship_exists(user_a=owner, user_b=viewer)
        )
        if owner.is_profile_private and not is_owner and not is_friend:
            raise PermissionDenied(
                'This profile is private for non-friends.',
                code='PROFILE_PRIVATE',
            )

        queryset = UserItem.objects.filter(user=owner).select_related('content')
        if not is_owner and not (owner.is_profile_private and is_friend):
            queryset = queryset.filter(visibility=UserItem.VISIBILITY_PUBLIC)
        status_param = self.request.query_params.get('status')
        if status_param:
            allowed_statuses = {choice[0] for choice in UserItem.STATUS_CHOICES}
            if status_param not in allowed_statuses:
                raise ValidationError(
                    {
                        'code': 'VALIDATION_ERROR',
                        'detail': (
                            'Invalid `status`. Supported values: '
                            + ', '.join(sorted(allowed_statuses))
                            + '.'
                        ),
                    }
                )
            queryset = queryset.filter(status=status_param)

        type_param = self.request.query_params.get('type')
        if type_param:
            allowed_types = {choice[0] for choice in ContentItem.TYPE_CHOICES}
            if type_param not in allowed_types:
                raise ValidationError(
                    {
                        'code': 'VALIDATION_ERROR',
                        'detail': (
                            'Invalid `type`. Supported values: '
                            + ', '.join(sorted(allowed_types))
                            + '.'
                        ),
                    }
                )
            queryset = queryset.filter(content__type=type_param)

        q = self.request.query_params.get('q')
        if q:
            queryset = queryset.filter(content__title__icontains=q.strip())

        return queryset.order_by('-updated_at')

    @extend_schema(
        parameters=[
            OpenApiParameter(
                name='status',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                enum=[choice[0] for choice in UserItem.STATUS_CHOICES],
                description='Filter by library item status.',
            ),
            OpenApiParameter(
                name='type',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                enum=[choice[0] for choice in ContentItem.TYPE_CHOICES],
                description='Filter by content type.',
            ),
            OpenApiParameter(
                name='q',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description='Partial title search (case-insensitive).',
            ),
        ]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class MyLibraryContentStateView(generics.GenericAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = MyLibraryContentStateSerializer

    def get(self, request, content_id: int):
        content = get_object_or_404(ContentItem, id=content_id)
        item = UserItem.objects.filter(user=request.user, content=content).first()
        if item is None:
            return Response({'in_library': False}, status=status.HTTP_200_OK)

        payload = {
            'in_library': True,
            'item_id': item.id,
            'status': item.status,
            'rating': item.rating,
            'visibility': item.visibility,
            'updated_at': item.updated_at,
        }
        serializer = self.get_serializer(payload)
        return Response(serializer.data, status=status.HTTP_200_OK)
