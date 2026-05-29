from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from apps.catalog.models import ContentItem
from apps.catalog.serializers import TagSerializer
from apps.library.models import UserItem
from apps.library.services import recalculate_content_rating


class UserItemCreateSerializer(serializers.ModelSerializer):
    content_id = serializers.PrimaryKeyRelatedField(source='content', queryset=ContentItem.objects.all())

    class Meta:
        model = UserItem
        fields = ('id', 'content_id', 'status', 'rating', 'visibility', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')

    def validate(self, attrs):
        user = self.context['request'].user
        content = attrs['content']
        existing_item = UserItem.objects.filter(user=user, content=content).first()
        if existing_item is not None:
            raise ValidationError(
                {
                    'code': 'ALREADY_IN_LIBRARY',
                    'detail': 'Item already exists in user library.',
                    'item': UserItemListSerializer(existing_item).data,
                },
                code='ALREADY_IN_LIBRARY',
            )
        return attrs

    def create(self, validated_data):
        item = UserItem.objects.create(user=self.context['request'].user, **validated_data)
        recalculate_content_rating(content=item.content)
        return item


class UserItemStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserItem
        fields = ('id', 'status', 'updated_at')
        read_only_fields = ('id', 'updated_at')


class UserItemRatingUpdateSerializer(serializers.ModelSerializer):
    rating = serializers.IntegerField(required=True, allow_null=True, min_value=1, max_value=10)

    class Meta:
        model = UserItem
        fields = ('id', 'rating', 'updated_at')
        read_only_fields = ('id', 'updated_at')

    def update(self, instance, validated_data):
        instance = super().update(instance, validated_data)
        recalculate_content_rating(content=instance.content)
        return instance


class LibraryContentSerializer(serializers.ModelSerializer):
    cover_url = serializers.SerializerMethodField()
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = ContentItem
        fields = ('id', 'title', 'type', 'release_date', 'average_rating', 'ratings_count', 'cover_url', 'tags')

    def get_cover_url(self, obj) -> str | None:
        if not obj.cover:
            return None
        return obj.cover.url


class UserItemListSerializer(serializers.ModelSerializer):
    content = LibraryContentSerializer(read_only=True)

    class Meta:
        model = UserItem
        fields = ('id', 'status', 'rating', 'visibility', 'content', 'created_at', 'updated_at')


class MyLibraryContentStateSerializer(serializers.Serializer):
    in_library = serializers.BooleanField()
    item_id = serializers.IntegerField(required=False)
    status = serializers.ChoiceField(choices=UserItem.STATUS_CHOICES, required=False)
    rating = serializers.IntegerField(allow_null=True, required=False)
    visibility = serializers.ChoiceField(choices=UserItem.VISIBILITY_CHOICES, required=False)
    updated_at = serializers.DateTimeField(required=False)
