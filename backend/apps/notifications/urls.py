from django.urls import path

from apps.notifications.views import (
    NotificationDeleteReadView,
    NotificationListView,
    NotificationMarkAllReadView,
    NotificationMarkReadView,
    NotificationUnreadCountView,
)

urlpatterns = [
    path('', NotificationListView.as_view(), name='notifications-list'),
    path('read-all/', NotificationMarkAllReadView.as_view(), name='notifications-mark-all-read'),
    path('read/', NotificationDeleteReadView.as_view(), name='notifications-delete-read'),
    path('unread-count/', NotificationUnreadCountView.as_view(), name='notifications-unread-count'),
    path('<int:notification_id>/read/', NotificationMarkReadView.as_view(), name='notifications-mark-read'),
]
