from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.notifications.models import Notification
from apps.notifications.serializers import (
    NotificationBulkActionSerializer,
    NotificationSerializer,
    NotificationUnreadCountSerializer,
)
from apps.notifications.services import delete_read_notifications, mark_all_notifications_read


class NotificationListView(generics.ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user).select_related(
            'actor_user__profile',
            'content',
        )


class NotificationMarkReadView(generics.GenericAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = NotificationSerializer

    def patch(self, request, notification_id: int):
        notification = get_object_or_404(
            Notification.objects.filter(user=request.user),
            id=notification_id,
        )
        if not notification.is_read:
            notification.is_read = True
            notification.save(update_fields=['is_read'])
        return Response(self.get_serializer(notification).data, status=status.HTTP_200_OK)


class NotificationMarkAllReadView(generics.GenericAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = NotificationBulkActionSerializer

    def patch(self, request):
        updated = mark_all_notifications_read(user=request.user)
        return Response({'updated_count': updated}, status=status.HTTP_200_OK)


class NotificationDeleteReadView(generics.GenericAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = NotificationBulkActionSerializer

    def delete(self, request):
        deleted = delete_read_notifications(user=request.user)
        return Response({'deleted_count': deleted}, status=status.HTTP_200_OK)


class NotificationUnreadCountView(generics.GenericAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = NotificationUnreadCountSerializer

    def get(self, request):
        unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
        return Response({'unread_count': unread_count}, status=status.HTTP_200_OK)
