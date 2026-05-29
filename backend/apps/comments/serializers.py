from rest_framework import serializers

from apps.catalog.models import ContentItem
from apps.comments.models import Comment


class CommentAuthorSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    username = serializers.CharField(read_only=True)
    is_premium = serializers.BooleanField(read_only=True)
    avatar = serializers.SerializerMethodField()

    def get_avatar(self, obj) -> str | None:
        profile = getattr(obj, "profile", None)
        if not profile or not profile.avatar:
            return None
        return profile.avatar.url


class CommentCreateSerializer(serializers.ModelSerializer):
    content_id = serializers.PrimaryKeyRelatedField(
        source="content", queryset=ContentItem.objects.all()
    )
    parent_id = serializers.PrimaryKeyRelatedField(
        source="parent",
        queryset=Comment.objects.all(),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Comment
        fields = ("id", "content_id", "parent_id", "text", "created_at")
        read_only_fields = ("id", "created_at")

    def validate(self, attrs):
        parent = attrs.get("parent")
        content = attrs["content"]
        if parent and parent.content_id != content.id:
            raise serializers.ValidationError(
                "Parent comment must belong to the same content item."
            )
        return attrs

    def create(self, validated_data):
        return Comment.objects.create(
            user=self.context["request"].user, **validated_data
        )


class CommentTreeSerializer(serializers.ModelSerializer):
    user = CommentAuthorSerializer(read_only=True)
    children = serializers.SerializerMethodField()
    likes_count = serializers.SerializerMethodField()
    is_liked_by_me = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = (
            "id",
            "user",
            "content",
            "parent",
            "text",
            "created_at",
            "likes_count",
            "is_liked_by_me",
            "children",
        )

    def get_children(self, obj) -> list[dict]:
        children_map = self.context.get("children_map", {})
        children = children_map.get(obj.id, [])
        return CommentTreeSerializer(children, many=True, context=self.context).data

    def get_likes_count(self, obj) -> int:
        likes_count_map = self.context.get("likes_count_map", {})
        return likes_count_map.get(obj.id, 0)

    def get_is_liked_by_me(self, obj) -> bool:
        liked_comment_ids = self.context.get("liked_comment_ids", set())
        return obj.id in liked_comment_ids
