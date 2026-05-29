from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.friends.models import FriendRequest, Friendship


class FriendRequestUserShortSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    username = serializers.CharField(read_only=True)
    is_premium = serializers.BooleanField(read_only=True)
    avatar = serializers.SerializerMethodField()

    def get_avatar(self, obj) -> str | None:
        profile = getattr(obj, "profile", None)
        if not profile or not profile.avatar:
            return None
        return profile.avatar.url


class FriendRequestSerializer(serializers.ModelSerializer):
    from_user_id = serializers.IntegerField(source="from_user.id", read_only=True)
    to_user_id = serializers.IntegerField(source="to_user.id", read_only=True)
    from_user = FriendRequestUserShortSerializer(read_only=True)
    to_user = FriendRequestUserShortSerializer(read_only=True)

    class Meta:
        model = FriendRequest
        fields = (
            "id",
            "from_user_id",
            "to_user_id",
            "from_user",
            "to_user",
            "status",
            "created_at",
            "updated_at",
        )


class FriendRequestSendSerializer(serializers.Serializer):
    to_user_id = serializers.IntegerField(required=False)
    to_username = serializers.CharField(required=False, allow_blank=False)

    def validate(self, attrs):
        requester = self.context["request"].user
        to_user_id = attrs.get("to_user_id")
        to_username = attrs.get("to_username")

        if bool(to_user_id) == bool(to_username):
            raise serializers.ValidationError(
                {
                    "code": "VALIDATION_ERROR",
                    "detail": "Provide exactly one of to_user_id or to_username.",
                }
            )

        user_model = get_user_model()
        if to_user_id:
            to_user = user_model.objects.filter(id=to_user_id).first()
        else:
            to_user = user_model.objects.filter(username=to_username).first()

        if to_user is None:
            raise serializers.ValidationError(
                {"code": "VALIDATION_ERROR", "detail": "Target user not found."}
            )

        if requester.id == to_user.id:
            raise serializers.ValidationError(
                {
                    "code": "VALIDATION_ERROR",
                    "detail": "Cannot send friend request to yourself.",
                }
            )

        attrs["to_user"] = to_user
        return attrs


class FriendRequestSendByIdSchemaSerializer(serializers.Serializer):
    to_user_id = serializers.IntegerField(required=True)


class FriendRequestSendByUsernameSchemaSerializer(serializers.Serializer):
    to_username = serializers.CharField(required=True, allow_blank=False)


class FriendRequestActionSerializer(serializers.Serializer):
    ACTION_ACCEPT = "accept"
    ACTION_REJECT = "reject"
    ACTION_CHOICES = (
        (ACTION_ACCEPT, "Accept"),
        (ACTION_REJECT, "Reject"),
    )

    action = serializers.ChoiceField(choices=ACTION_CHOICES)


class FriendListItemSerializer(serializers.ModelSerializer):
    friend_id = serializers.SerializerMethodField()
    friend_username = serializers.SerializerMethodField()
    friend_is_premium = serializers.SerializerMethodField()
    friend_avatar = serializers.SerializerMethodField()

    class Meta:
        model = Friendship
        fields = (
            "id",
            "friend_id",
            "friend_username",
            "friend_is_premium",
            "friend_avatar",
            "created_at",
        )

    def get_friend_id(self, obj) -> int:
        current_user = self.context["request"].user
        return obj.user2_id if obj.user1_id == current_user.id else obj.user1_id

    def get_friend_username(self, obj) -> str:
        current_user = self.context["request"].user
        friend = obj.user2 if obj.user1_id == current_user.id else obj.user1
        return friend.username

    def get_friend_avatar(self, obj) -> str | None:
        current_user = self.context["request"].user
        friend = obj.user2 if obj.user1_id == current_user.id else obj.user1
        profile = getattr(friend, "profile", None)
        if not profile or not profile.avatar:
            return None
        return profile.avatar.url

    def get_friend_is_premium(self, obj) -> bool:
        current_user = self.context["request"].user
        friend = obj.user2 if obj.user1_id == current_user.id else obj.user1
        return friend.is_premium
