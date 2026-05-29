from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.views import (
    AdminUserDetailView,
    AdminUserListView,
    MeAvatarView,
    LoginView,
    MePremiumActivateView,
    MePremiumDeactivateView,
    MePrivacyUpdateView,
    MeProfileUpdateView,
    MeView,
    RegisterView,
    UserPublicProfileView,
    UserSearchView,
    UserStatsView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="users-register"),
    path("login/", LoginView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("admin/users/", AdminUserListView.as_view(), name="users-admin-list"),
    path(
        "admin/users/<int:user_id>/",
        AdminUserDetailView.as_view(),
        name="users-admin-detail",
    ),
    path("me/", MeView.as_view(), name="users-me"),
    path("me/privacy/", MePrivacyUpdateView.as_view(), name="users-me-privacy"),
    path("me/profile/", MeProfileUpdateView.as_view(), name="users-me-profile"),
    path("me/avatar/", MeAvatarView.as_view(), name="users-me-avatar"),
    path(
        "me/premium/activate/",
        MePremiumActivateView.as_view(),
        name="users-me-premium-activate",
    ),
    path(
        "me/premium/deactivate/",
        MePremiumDeactivateView.as_view(),
        name="users-me-premium-deactivate",
    ),
    path("search/", UserSearchView.as_view(), name="users-search"),
    path(
        "<int:user_id>/profile/", UserPublicProfileView.as_view(), name="users-profile"
    ),
    path("<int:user_id>/stats/", UserStatsView.as_view(), name="users-stats"),
]
