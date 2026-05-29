from django.urls import path

from apps.friends.views import (
    FriendDeleteView,
    FriendRequestCancelView,
    IncomingFriendRequestListView,
    OutgoingFriendRequestListView,
    FriendRequestRespondView,
    FriendRequestSendView,
    FriendsListView,
)

urlpatterns = [
    path('requests/', FriendRequestSendView.as_view(), name='friends-request-send'),
    path('requests/incoming/', IncomingFriendRequestListView.as_view(), name='friends-requests-incoming'),
    path('requests/outgoing/', OutgoingFriendRequestListView.as_view(), name='friends-requests-outgoing'),
    path('requests/<int:request_id>/', FriendRequestRespondView.as_view(), name='friends-request-respond'),
    path('requests/<int:request_id>/cancel/', FriendRequestCancelView.as_view(), name='friends-request-cancel'),
    path('list/', FriendsListView.as_view(), name='friends-list'),
    path('<int:friend_user_id>/', FriendDeleteView.as_view(), name='friends-delete'),
]
