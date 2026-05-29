from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from django.db.models import Q
from drf_spectacular.utils import PolymorphicProxySerializer, extend_schema
from rest_framework import generics, status
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.friends.models import FriendRequest, Friendship
from apps.friends.serializers import (
    FriendListItemSerializer,
    FriendRequestActionSerializer,
    FriendRequestSendByIdSchemaSerializer,
    FriendRequestSendByUsernameSchemaSerializer,
    FriendRequestSendSerializer,
    FriendRequestSerializer,
)
from apps.friends.services import create_friendship, friendship_exists, get_canonical_user_pair
from apps.notifications.services import (
    create_friend_request_notification,
    delete_friend_request_notification,
    mark_friend_request_notification_read,
)


class FriendRequestSendView(generics.GenericAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = FriendRequestSendSerializer

    @extend_schema(
        request=PolymorphicProxySerializer(
            component_name='FriendRequestSendRequest',
            serializers=[FriendRequestSendByIdSchemaSerializer, FriendRequestSendByUsernameSchemaSerializer],
            resource_type_field_name=None,
        ),
        responses={201: FriendRequestSerializer},
    )
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        requester = request.user
        to_user = serializer.validated_data['to_user']

        if friendship_exists(user_a=requester, user_b=to_user):
            raise ValidationError('Users are already friends.')

        opposite_pending_exists = FriendRequest.objects.filter(
            from_user=to_user,
            to_user=requester,
            status=FriendRequest.STATUS_PENDING,
        ).exists()
        if opposite_pending_exists:
            return Response(
                {
                    'code': 'FRIEND_REQUEST_ALREADY_EXISTS',
                    'detail': 'Incoming friend request already exists from this user.',
                },
                status=status.HTTP_409_CONFLICT,
            )

        request_obj, created = FriendRequest.objects.get_or_create(
            from_user=requester,
            to_user=to_user,
            defaults={'status': FriendRequest.STATUS_PENDING},
        )

        if not created:
            if request_obj.status == FriendRequest.STATUS_PENDING:
                return Response(
                    {
                        'code': 'FRIEND_REQUEST_ALREADY_EXISTS',
                        'detail': 'Friend request already pending.',
                    },
                    status=status.HTTP_409_CONFLICT,
                )
            request_obj.status = FriendRequest.STATUS_PENDING
            request_obj.save(update_fields=['status', 'updated_at'])

        create_friend_request_notification(user=to_user, friend_request_id=request_obj.id)
        return Response(FriendRequestSerializer(request_obj).data, status=status.HTTP_201_CREATED)


class FriendRequestRespondView(generics.GenericAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = FriendRequestActionSerializer
    queryset = FriendRequest.objects.select_related('from_user', 'to_user')
    lookup_url_kwarg = 'request_id'

    def patch(self, request, request_id: int):
        request_obj = get_object_or_404(self.get_queryset(), id=request_id)
        if request_obj.to_user_id != request.user.id:
            raise PermissionDenied('Only recipient can respond to friend request.')
        if request_obj.status != FriendRequest.STATUS_PENDING:
            raise ValidationError('Only pending friend requests can be processed.')

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        action = serializer.validated_data['action']

        if action == FriendRequestActionSerializer.ACTION_ACCEPT:
            request_obj.status = FriendRequest.STATUS_ACCEPTED
            request_obj.save(update_fields=['status', 'updated_at'])
            create_friendship(user_a=request_obj.from_user, user_b=request_obj.to_user)
        else:
            request_obj.status = FriendRequest.STATUS_REJECTED
            request_obj.save(update_fields=['status', 'updated_at'])

        mark_friend_request_notification_read(user=request.user, friend_request_id=request_obj.id)
        return Response(FriendRequestSerializer(request_obj).data, status=status.HTTP_200_OK)


class FriendRequestCancelView(generics.DestroyAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = FriendRequestSerializer
    queryset = FriendRequest.objects.select_related('from_user', 'to_user')
    lookup_url_kwarg = 'request_id'

    def get_object(self):
        request_obj = super().get_object()
        if request_obj.from_user_id != self.request.user.id:
            raise PermissionDenied('Only sender can cancel friend request.')
        if request_obj.status != FriendRequest.STATUS_PENDING:
            raise ValidationError('Only pending friend request can be canceled.')
        return request_obj

    def perform_destroy(self, instance):
        delete_friend_request_notification(user=instance.to_user, friend_request_id=instance.id)
        instance.delete()


class IncomingFriendRequestListView(generics.ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = FriendRequestSerializer

    def get_queryset(self):
        return FriendRequest.objects.filter(
            to_user=self.request.user,
            status=FriendRequest.STATUS_PENDING,
        ).select_related('from_user', 'to_user').order_by('-created_at')


class OutgoingFriendRequestListView(generics.ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = FriendRequestSerializer

    def get_queryset(self):
        return FriendRequest.objects.filter(
            from_user=self.request.user,
            status=FriendRequest.STATUS_PENDING,
        ).select_related('from_user', 'to_user').order_by('-created_at')


class FriendsListView(generics.ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = FriendListItemSerializer

    def get_queryset(self):
        user = self.request.user
        return Friendship.objects.filter(Q(user1=user) | Q(user2=user)).select_related(
            'user1',
            'user2',
        ).order_by('-created_at')


class FriendDeleteView(generics.DestroyAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = FriendListItemSerializer

    def get_object(self):
        friend_user = get_object_or_404(get_user_model(), id=self.kwargs['friend_user_id'])
        left, right = get_canonical_user_pair(user_a=self.request.user, user_b=friend_user)
        friendship = Friendship.objects.filter(user1=left, user2=right).first()
        if friendship is None:
            raise NotFound('Users are not friends.', code='NOT_FRIEND')
        return friendship
