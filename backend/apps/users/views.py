from django.contrib.auth import get_user_model
from django.conf import settings
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiTypes,
    extend_schema,
    extend_schema_view,
)
from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.friends.services import friendship_exists
from apps.users.serializers import (
    AdminUserSerializer,
    AdminUserUpdateSerializer,
    AvatarUploadSerializer,
    LoginSerializer,
    MeSerializer,
    MeProfileUpdateSerializer,
    PrivacyUpdateSerializer,
    RegistrationSerializer,
    UserPublicProfileSerializer,
    UserSearchSerializer,
    UserStatsSerializer,
)
from apps.users.permissions import IsAdmin
from apps.users.services import (
    build_friendship_state_map,
    build_public_profile_counters,
    build_user_stats,
    clear_user_avatar,
    delete_user_account,
    set_user_about,
    set_user_avatar,
)


class RegisterView(generics.CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = (permissions.AllowAny,)


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer


@extend_schema_view(
    get=extend_schema(
        parameters=[
            OpenApiParameter(
                name="q",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Optional username substring filter.",
            ),
            OpenApiParameter(
                name="role",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Optional role filter: user, editor, admin.",
            ),
        ]
    )
)
class AdminUserListView(generics.ListAPIView):
    serializer_class = AdminUserSerializer
    permission_classes = (IsAdmin,)

    def get_queryset(self):
        queryset = get_user_model().objects.select_related("profile").order_by("id")

        q = self.request.query_params.get("q", "").strip()
        if q:
            queryset = queryset.filter(username__icontains=q)

        role = self.request.query_params.get("role", "").strip()
        if role:
            queryset = queryset.filter(role=role)

        return queryset


class AdminUserDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AdminUserSerializer
    permission_classes = (IsAdmin,)
    lookup_url_kwarg = "user_id"
    http_method_names = ("get", "patch", "delete")

    def get_queryset(self):
        return get_user_model().objects.select_related("profile")

    @extend_schema(
        request=AdminUserUpdateSerializer,
        responses={200: AdminUserSerializer},
    )
    def patch(self, request, *args, **kwargs):
        user = self.get_object()
        serializer = AdminUserUpdateSerializer(
            user,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        user.refresh_from_db()
        return Response(AdminUserSerializer(user).data, status=status.HTTP_200_OK)

    def delete(self, request, *args, **kwargs):
        user = self.get_object()
        if user.id == request.user.id:
            raise ValidationError(
                {
                    "code": "VALIDATION_ERROR",
                    "detail": "Admin cannot delete own account through admin API.",
                }
            )
        delete_user_account(user=user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(generics.RetrieveDestroyAPIView):
    serializer_class = MeSerializer
    permission_classes = (permissions.IsAuthenticated,)
    http_method_names = ("get", "delete")

    def get_object(self):
        return self.request.user

    def delete(self, request, *args, **kwargs):
        delete_user_account(user=request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MePrivacyUpdateView(generics.UpdateAPIView):
    serializer_class = PrivacyUpdateSerializer
    permission_classes = (permissions.IsAuthenticated,)
    http_method_names = ("patch",)

    def get_object(self):
        return self.request.user


class MeProfileUpdateView(generics.UpdateAPIView):
    serializer_class = MeProfileUpdateSerializer
    permission_classes = (permissions.IsAuthenticated,)
    http_method_names = ("patch",)

    def get_object(self):
        return getattr(self.request.user, "profile", None)

    def patch(self, request, *args, **kwargs):
        profile = getattr(request.user, "profile", None)
        serializer = self.get_serializer(
            instance=profile, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        updated_profile = set_user_about(
            user=request.user,
            about=serializer.validated_data.get("about"),
        )
        return Response(
            self.get_serializer(updated_profile).data, status=status.HTTP_200_OK
        )


class UserStatsView(generics.GenericAPIView):
    serializer_class = UserStatsSerializer
    permission_classes = (permissions.AllowAny,)

    def get(self, request, user_id: int):
        owner = get_object_or_404(get_user_model(), id=user_id)
        viewer = request.user
        is_owner = viewer.is_authenticated and viewer.id == owner.id
        is_friend = (
            viewer.is_authenticated
            and not is_owner
            and friendship_exists(user_a=owner, user_b=viewer)
        )
        if owner.is_profile_private and not is_owner and not is_friend:
            raise PermissionDenied(
                "This profile is private for non-friends.",
                code="PROFILE_PRIVATE",
            )

        data = build_user_stats(user=owner)
        return Response(self.get_serializer(instance=data).data)


@extend_schema_view(
    get=extend_schema(
        parameters=[
            OpenApiParameter(
                name="q",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=True,
                description="Username substring for search.",
            )
        ]
    )
)
class UserSearchView(generics.ListAPIView):
    serializer_class = UserSearchSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        q = self.request.query_params.get("q", "").strip()
        if not q:
            raise ValidationError(
                {
                    "code": "VALIDATION_ERROR",
                    "detail": "Query parameter q must not be empty.",
                }
            )
        user_model = get_user_model()
        return (
            user_model.objects.filter(username__icontains=q)
            .select_related("profile")
            .order_by("username", "id")
        )

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        users = list(page) if page is not None else list(queryset)

        state_map = build_friendship_state_map(
            viewer=request.user,
            candidate_user_ids=[user.id for user in users],
        )

        serializer = self.get_serializer(
            users, many=True, context={"friendship_state_map": state_map}
        )
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)


class UserPublicProfileView(generics.GenericAPIView):
    serializer_class = UserPublicProfileSerializer
    permission_classes = (permissions.AllowAny,)

    def get(self, request, user_id: int):
        owner = get_object_or_404(get_user_model(), id=user_id)
        viewer = request.user
        is_owner = viewer.is_authenticated and viewer.id == owner.id
        is_friend = (
            viewer.is_authenticated
            and not is_owner
            and friendship_exists(user_a=owner, user_b=viewer)
        )
        if owner.is_profile_private and not is_owner and not is_friend:
            raise PermissionDenied(
                "This profile is private for non-friends.",
                code="PROFILE_PRIVATE",
            )

        if viewer.is_authenticated:
            state_map = build_friendship_state_map(
                viewer=viewer, candidate_user_ids=[owner.id]
            )
        else:
            state_map = {owner.id: "none"}

        counters = build_public_profile_counters(user=owner)
        serializer = self.get_serializer(
            owner,
            context={
                "friendship_state_map": state_map,
                "profile_counters": counters,
            },
        )
        return Response(serializer.data)


class MeAvatarView(generics.GenericAPIView):
    serializer_class = MeSerializer
    permission_classes = (permissions.IsAuthenticated,)
    parser_classes = (MultiPartParser, FormParser)

    @extend_schema(
        request=AvatarUploadSerializer,
        responses={200: MeSerializer},
    )
    def patch(self, request):
        avatar = request.FILES.get("avatar")
        if not avatar:
            raise ValidationError(
                {"code": "VALIDATION_ERROR", "detail": "Avatar file is required."}
            )

        set_user_avatar(user=request.user, avatar_file=avatar)
        request.user.refresh_from_db()
        return Response(MeSerializer(request.user).data, status=status.HTTP_200_OK)

    @extend_schema(
        request=None,
        responses={200: MeSerializer},
    )
    def delete(self, request):
        clear_user_avatar(user=request.user)
        request.user.refresh_from_db()
        return Response(MeSerializer(request.user).data, status=status.HTTP_200_OK)


class MePremiumActivateView(generics.GenericAPIView):
    serializer_class = MeSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        if not settings.DEBUG and not request.user.is_staff:
            raise PermissionDenied(
                "Premium debug endpoint is disabled.",
                code="FORBIDDEN",
            )

        user = request.user
        if not user.is_premium:
            user.is_premium = True
            user.save(update_fields=["is_premium", "updated_at"])

        user.refresh_from_db()
        return Response(MeSerializer(user).data, status=status.HTTP_200_OK)


class MePremiumDeactivateView(generics.GenericAPIView):
    serializer_class = MeSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        if not settings.DEBUG and not request.user.is_staff:
            raise PermissionDenied(
                "Premium debug endpoint is disabled.",
                code="FORBIDDEN",
            )

        user = request.user
        if user.is_premium:
            user.is_premium = False
            user.save(update_fields=["is_premium", "updated_at"])

        user.refresh_from_db()
        return Response(MeSerializer(user).data, status=status.HTTP_200_OK)
