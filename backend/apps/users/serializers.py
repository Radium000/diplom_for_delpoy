from django.contrib.auth import get_user_model
from django.db import transaction
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.users.models import Profile

FRIENDSHIP_STATE_CHOICES = (
    ("self", "self"),
    ("friend", "friend"),
    ("incoming", "incoming"),
    ("outgoing", "outgoing"),
    ("none", "none"),
)


class RegistrationSerializer(serializers.ModelSerializer):
    username = serializers.CharField(
        max_length=150,
        error_messages={
            "blank": "Введите имя пользователя.",
            "required": "Введите имя пользователя.",
            "max_length": "Имя пользователя не должно быть длиннее 150 символов.",
        },
    )
    password = serializers.CharField(write_only=True)

    class Meta:
        model = get_user_model()
        fields = ("id", "username", "password", "role", "is_profile_private")
        read_only_fields = ("id", "role", "is_profile_private")

    def validate_username(self, value):
        if get_user_model().objects.filter(username=value).exists():
            raise serializers.ValidationError("Пользователь с таким именем уже существует.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        password = validated_data.pop("password")
        user = get_user_model().objects.create_user(password=password, **validated_data)
        Profile.objects.create(user=user)
        return user


class LoginSerializer(TokenObtainPairSerializer):
    default_error_messages = {
        "no_active_account": "Неверное имя пользователя или пароль.",
    }


class MeSerializer(serializers.ModelSerializer):
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = (
            "id",
            "username",
            "role",
            "is_profile_private",
            "is_premium",
            "avatar",
        )

    def get_avatar(self, obj) -> str | None:
        profile = getattr(obj, "profile", None)
        if not profile or not profile.avatar:
            return None
        return profile.avatar.url


class PrivacyUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ("is_profile_private",)


class AvatarUploadSerializer(serializers.Serializer):
    avatar = serializers.FileField(required=True)


class MeProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ("about",)


class UserStatsSerializer(serializers.Serializer):
    by_type = serializers.DictField(child=serializers.IntegerField(), read_only=True)
    by_status = serializers.DictField(child=serializers.IntegerField(), read_only=True)
    average_rating_by_type = serializers.DictField(
        child=serializers.FloatField(allow_null=True),
        read_only=True,
    )
    by_status_by_type = serializers.DictField(
        child=serializers.DictField(child=serializers.IntegerField()),
        read_only=True,
    )
    items_count_total = serializers.IntegerField(read_only=True)
    ratings_count_by_type = serializers.DictField(
        child=serializers.IntegerField(), read_only=True
    )
    last_activity_at = serializers.DateTimeField(allow_null=True, read_only=True)


class UserPublicProfileSerializer(serializers.ModelSerializer):
    avatar = serializers.SerializerMethodField()
    friendship_state = serializers.SerializerMethodField()
    about = serializers.SerializerMethodField()
    friends_count = serializers.SerializerMethodField()
    library_items_count = serializers.SerializerMethodField()
    ratings_count = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = (
            "id",
            "username",
            "avatar",
            "role",
            "is_profile_private",
            "is_premium",
            "friendship_state",
            "about",
            "friends_count",
            "library_items_count",
            "ratings_count",
            "created_at",
        )

    def get_avatar(self, obj) -> str | None:
        profile = getattr(obj, "profile", None)
        if not profile or not profile.avatar:
            return None
        return profile.avatar.url

    @extend_schema_field(
        serializers.ChoiceField(choices=FRIENDSHIP_STATE_CHOICES, read_only=True)
    )
    def get_friendship_state(self, obj) -> str:
        state_map = self.context.get("friendship_state_map", {})
        return state_map.get(obj.id, "none")

    def get_about(self, obj) -> str | None:
        profile = getattr(obj, "profile", None)
        if not profile:
            return None
        return profile.about

    def get_friends_count(self, obj) -> int:
        counters = self.context.get("profile_counters", {})
        return counters.get("friends_count", 0)

    def get_library_items_count(self, obj) -> int:
        counters = self.context.get("profile_counters", {})
        return counters.get("library_items_count", 0)

    def get_ratings_count(self, obj) -> int:
        counters = self.context.get("profile_counters", {})
        return counters.get("ratings_count", 0)


class UserSearchSerializer(serializers.ModelSerializer):
    avatar = serializers.SerializerMethodField()
    friendship_state = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = (
            "id",
            "username",
            "avatar",
            "is_profile_private",
            "is_premium",
            "friendship_state",
        )

    def get_avatar(self, obj) -> str | None:
        profile = getattr(obj, "profile", None)
        if not profile or not profile.avatar:
            return None
        return profile.avatar.url

    @extend_schema_field(
        serializers.ChoiceField(choices=FRIENDSHIP_STATE_CHOICES, read_only=True)
    )
    def get_friendship_state(self, obj) -> str:
        state_map = self.context.get("friendship_state_map", {})
        return state_map.get(obj.id, "none")


class AdminUserSerializer(serializers.ModelSerializer):
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = (
            "id",
            "username",
            "role",
            "is_profile_private",
            "is_premium",
            "is_active",
            "is_staff",
            "is_superuser",
            "avatar",
            "date_joined",
            "created_at",
            "updated_at",
        )

    def get_avatar(self, obj) -> str | None:
        profile = getattr(obj, "profile", None)
        if not profile or not profile.avatar:
            return None
        return profile.avatar.url


class AdminUserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ("role", "is_profile_private", "is_premium", "is_active")
        extra_kwargs = {
            "role": {"required": False},
            "is_profile_private": {"required": False},
            "is_premium": {"required": False},
            "is_active": {"required": False},
        }

    def validate(self, attrs):
        request = self.context.get("request")
        if not request or not self.instance or self.instance.id != request.user.id:
            return attrs

        user_model = get_user_model()
        if attrs.get("role") and attrs["role"] != user_model.ROLE_ADMIN:
            raise serializers.ValidationError(
                {"role": "Admin cannot remove own admin role."}
            )
        if attrs.get("is_active") is False:
            raise serializers.ValidationError(
                {"is_active": "Admin cannot deactivate own account."}
            )
        return attrs
