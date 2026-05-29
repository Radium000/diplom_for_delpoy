from rest_framework import serializers

from apps.catalog.models import (
    Book,
    Country,
    ContentRelation,
    ContentItem,
    Creator,
    Credit,
    Game,
    GameGenre,
    GameMode,
    Genre,
    Movie,
    Platform,
    Season,
    Series,
    Tag,
)
from apps.notifications.serializers import NotificationSerializer


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ('id', 'name')


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ('id', 'name')


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ('id', 'name')


class CreatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Creator
        fields = ('id', 'name', 'type')


class SeriesSerializer(serializers.ModelSerializer):
    country = CountrySerializer(read_only=True)
    country_id = serializers.PrimaryKeyRelatedField(source='country', read_only=True)
    cover_url = serializers.SerializerMethodField()

    class Meta:
        model = Series
        fields = (
            'id',
            'title',
            'original_title',
            'description',
            'country',
            'country_id',
            'cover_url',
        )

    def get_cover_url(self, obj) -> str | None:
        if not obj.cover:
            return None
        return obj.cover.url


class CreditSerializer(serializers.ModelSerializer):
    creator = CreatorSerializer(read_only=True)

    class Meta:
        model = Credit
        fields = ('id', 'creator', 'role')


class CreditManageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Credit
        fields = ('id', 'content', 'creator', 'role', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')


class ContentItemListSerializer(serializers.ModelSerializer):
    genres = GenreSerializer(many=True, read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    cover_url = serializers.SerializerMethodField()

    class Meta:
        model = ContentItem
        fields = (
            'id',
            'title',
            'type',
            'release_date',
            'average_rating',
            'ratings_count',
            'cover_url',
            'genres',
            'tags',
        )

    def get_cover_url(self, obj) -> str | None:
        if not obj.cover:
            return None
        return obj.cover.url


class ContentCardSerializer(serializers.ModelSerializer):
    cover_url = serializers.SerializerMethodField()

    class Meta:
        model = ContentItem
        fields = (
            'id',
            'title',
            'type',
            'release_date',
            'average_rating',
            'ratings_count',
            'cover_url',
        )

    def get_cover_url(self, obj) -> str | None:
        if not obj.cover:
            return None
        return obj.cover.url


class ContentItemDetailSerializer(serializers.ModelSerializer):
    genres = GenreSerializer(many=True, read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    credits = CreditSerializer(many=True, read_only=True)
    specific = serializers.SerializerMethodField()
    relations = serializers.SerializerMethodField()
    cover_url = serializers.SerializerMethodField()
    country = CountrySerializer(read_only=True)
    country_id = serializers.PrimaryKeyRelatedField(source='country', read_only=True)

    class Meta:
        model = ContentItem
        fields = (
            'id',
            'title',
            'description',
            'type',
            'year',
            'release_date',
            'country',
            'country_id',
            'average_rating',
            'ratings_count',
            'cover_url',
            'genres',
            'tags',
            'credits',
            'specific',
            'relations',
        )

    def get_cover_url(self, obj) -> str | None:
        if not obj.cover:
            return None
        return obj.cover.url

    def get_specific(self, obj) -> dict | None:
        if obj.type == ContentItem.TYPE_GAME and hasattr(obj, 'game'):
            return GameDetailSerializer(obj.game).data
        if obj.type == ContentItem.TYPE_MOVIE and hasattr(obj, 'movie'):
            return MovieDetailSerializer(obj.movie).data
        if obj.type == ContentItem.TYPE_BOOK and hasattr(obj, 'book'):
            return BookDetailSerializer(obj.book).data
        if obj.type == ContentItem.TYPE_SEASON and hasattr(obj, 'season'):
            return SeasonDetailSerializer(obj.season).data
        return None

    def get_relations(self, obj) -> list[dict]:
        result = []

        for relation in obj.outgoing_relations.all():
            result.append(
                {
                    'id': relation.id,
                    'relation_type': relation.relation_type,
                    'direction': 'outgoing',
                    'related_content': ContentItemListSerializer(relation.to_content).data,
                }
            )

        for relation in obj.incoming_relations.all():
            relation_type = relation.relation_type
            if relation_type == ContentRelation.TYPE_SEQUEL:
                relation_type = ContentRelation.TYPE_PREQUEL
            result.append(
                {
                    'id': relation.id,
                    'relation_type': relation_type,
                    'direction': 'incoming',
                    'related_content': ContentItemListSerializer(relation.from_content).data,
                }
            )
        return result


class ContentItemWriteSerializer(serializers.ModelSerializer):
    genre_ids = serializers.PrimaryKeyRelatedField(
        source='genres',
        many=True,
        queryset=Genre.objects.all(),
        required=False,
    )
    country_id = serializers.PrimaryKeyRelatedField(
        source='country',
        queryset=Country.objects.all(),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = ContentItem
        fields = (
            'id',
            'title',
            'description',
            'type',
            'year',
            'release_date',
            'country_id',
            'average_rating',
            'ratings_count',
            'genre_ids',
        )


class GameGenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = GameGenre
        fields = ('id', 'name')


class GameModeSerializer(serializers.ModelSerializer):
    class Meta:
        model = GameMode
        fields = ('id', 'name')


class PlatformSerializer(serializers.ModelSerializer):
    class Meta:
        model = Platform
        fields = ('id', 'name')


class GameDetailSerializer(serializers.ModelSerializer):
    developer = CreatorSerializer(read_only=True)
    game_genres = GameGenreSerializer(many=True, read_only=True)
    modes = GameModeSerializer(many=True, read_only=True)
    platforms = PlatformSerializer(many=True, read_only=True)

    class Meta:
        model = Game
        fields = ('id', 'developer', 'game_genres', 'modes', 'platforms')


class MovieDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ('id', 'duration_minutes')


class BookDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ('id', 'pages')


class SeasonDetailSerializer(serializers.ModelSerializer):
    series = SeriesSerializer(read_only=True)
    other_seasons = serializers.SerializerMethodField()

    class Meta:
        model = Season
        fields = (
            'id',
            'series',
            'season_number',
            'episodes_count',
            'episode_duration_avg',
            'other_seasons',
        )

    def get_other_seasons(self, obj) -> list[dict]:
        sibling_seasons = (
            obj.series.seasons
            .exclude(pk=obj.pk)
            .select_related('content')
            .prefetch_related('content__genres')
            .order_by('season_number', 'id')
        )
        result = []
        for season in sibling_seasons:
            row = ContentItemListSerializer(season.content).data
            row['season_number'] = season.season_number
            result.append(row)
        return result


class BaseTypedCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255)
    description = serializers.CharField()
    year = serializers.IntegerField()
    release_date = serializers.DateField(required=False, allow_null=True)
    country_id = serializers.PrimaryKeyRelatedField(
        source='country',
        queryset=Country.objects.all(),
        required=False,
        allow_null=True,
    )
    genre_ids = serializers.PrimaryKeyRelatedField(many=True, queryset=Genre.objects.all(), required=False)
    tag_ids = serializers.PrimaryKeyRelatedField(many=True, queryset=Tag.objects.all(), required=False)


class GameCreateSerializer(BaseTypedCreateSerializer):
    developer_id = serializers.PrimaryKeyRelatedField(
        queryset=Creator.objects.all(),
        required=False,
        allow_null=True,
    )
    platform_ids = serializers.PrimaryKeyRelatedField(many=True, queryset=Platform.objects.all(), required=False)
    game_genre_ids = serializers.PrimaryKeyRelatedField(many=True, queryset=GameGenre.objects.all(), required=False)
    mode_ids = serializers.PrimaryKeyRelatedField(many=True, queryset=GameMode.objects.all(), required=False)


class MovieCreateSerializer(BaseTypedCreateSerializer):
    duration_minutes = serializers.IntegerField(min_value=1)


class BookCreateSerializer(BaseTypedCreateSerializer):
    pages = serializers.IntegerField(min_value=1)


class SeriesManageSerializer(serializers.ModelSerializer):
    country_id = serializers.PrimaryKeyRelatedField(
        source='country',
        queryset=Country.objects.all(),
        required=False,
        allow_null=True,
    )

    class Meta:
        model = Series
        fields = ('id', 'title', 'original_title', 'description', 'country_id')


class SeasonCreateSerializer(BaseTypedCreateSerializer):
    series_id = serializers.PrimaryKeyRelatedField(
        source='series',
        queryset=Series.objects.all(),
    )
    season_number = serializers.IntegerField(min_value=1)
    episodes_count = serializers.IntegerField(min_value=1)
    episode_duration_avg = serializers.IntegerField(min_value=1, required=False, allow_null=True)


class BaseTypedUpdateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=255, required=False)
    description = serializers.CharField(required=False)
    year = serializers.IntegerField(required=False)
    release_date = serializers.DateField(required=False, allow_null=True)
    country_id = serializers.PrimaryKeyRelatedField(
        source='country',
        queryset=Country.objects.all(),
        required=False,
        allow_null=True,
    )
    genre_ids = serializers.PrimaryKeyRelatedField(many=True, queryset=Genre.objects.all(), required=False)
    tag_ids = serializers.PrimaryKeyRelatedField(many=True, queryset=Tag.objects.all(), required=False)


class GameUpdateSerializer(BaseTypedUpdateSerializer):
    developer_id = serializers.PrimaryKeyRelatedField(
        queryset=Creator.objects.all(),
        required=False,
        allow_null=True,
    )
    platform_ids = serializers.PrimaryKeyRelatedField(many=True, queryset=Platform.objects.all(), required=False)
    game_genre_ids = serializers.PrimaryKeyRelatedField(many=True, queryset=GameGenre.objects.all(), required=False)
    mode_ids = serializers.PrimaryKeyRelatedField(many=True, queryset=GameMode.objects.all(), required=False)


class MovieUpdateSerializer(BaseTypedUpdateSerializer):
    duration_minutes = serializers.IntegerField(min_value=1, required=False)


class BookUpdateSerializer(BaseTypedUpdateSerializer):
    pages = serializers.IntegerField(min_value=1, required=False)


class SeasonUpdateSerializer(BaseTypedUpdateSerializer):
    series_id = serializers.PrimaryKeyRelatedField(
        source='series',
        queryset=Series.objects.all(),
        required=False,
    )
    season_number = serializers.IntegerField(min_value=1, required=False)
    episodes_count = serializers.IntegerField(min_value=1, required=False)
    episode_duration_avg = serializers.IntegerField(min_value=1, required=False, allow_null=True)


class ContentCoverUploadSerializer(serializers.Serializer):
    cover = serializers.FileField(required=True, write_only=True)


class HomeResponseSerializer(serializers.Serializer):
    recent_releases = ContentCardSerializer(many=True)
    popular = ContentCardSerializer(many=True)
    recommended_for_you = ContentCardSerializer(many=True)
    notifications_preview = NotificationSerializer(many=True, required=False)
    unread_notifications_count = serializers.IntegerField(required=False)


class ContentRelationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContentRelation
        fields = (
            'id',
            'from_content',
            'to_content',
            'relation_type',
            'created_at',
            'updated_at',
        )


class ContentRelationCreateSerializer(serializers.Serializer):
    RELATION_TYPE_CHOICES = ContentRelation.TYPE_CHOICES + (
        (ContentRelation.TYPE_PREQUEL, 'Prequel'),
    )

    from_content_id = serializers.PrimaryKeyRelatedField(queryset=ContentItem.objects.all())
    to_content_id = serializers.PrimaryKeyRelatedField(queryset=ContentItem.objects.all())
    relation_type = serializers.ChoiceField(choices=RELATION_TYPE_CHOICES)

    def validate(self, attrs):
        if attrs['from_content_id'] == attrs['to_content_id']:
            raise serializers.ValidationError('from_content and to_content must be different.')
        return attrs
