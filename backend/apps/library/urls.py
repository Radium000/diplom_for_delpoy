from django.urls import path

from apps.library.views import (
    MyLibraryContentStateView,
    UserItemCreateView,
    UserItemDeleteView,
    UserItemRatingUpdateView,
    UserItemStatusUpdateView,
    UserPublicLibraryView,
)

urlpatterns = [
    path('items/', UserItemCreateView.as_view(), name='library-item-create'),
    path('items/<int:pk>/', UserItemDeleteView.as_view(), name='library-item-delete'),
    path('items/<int:pk>/status/', UserItemStatusUpdateView.as_view(), name='library-item-status-update'),
    path('items/<int:pk>/rating/', UserItemRatingUpdateView.as_view(), name='library-item-rating-update'),
    path('me/content/<int:content_id>/', MyLibraryContentStateView.as_view(), name='library-me-content-state'),
    path('users/<int:user_id>/items/', UserPublicLibraryView.as_view(), name='library-user-items'),
]
