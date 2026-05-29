from django.shortcuts import get_object_or_404
from drf_spectacular.utils import (
    OpenApiParameter,
    OpenApiTypes,
    extend_schema,
    extend_schema_view,
)
from rest_framework import generics, status, viewsets
from rest_framework.filters import OrderingFilter
from rest_framework.exceptions import NotFound
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.serializers import ValidationError
from rest_framework.views import APIView

from apps.catalog.models import (
    ContentItem,
    ContentRelation,
    Country,
    Creator,
    Credit,
    GameGenre,
    GameMode,
    Genre,
    Platform,
    Series,
    Tag,
)
from apps.catalog.serializers import (
    BookCreateSerializer,
    BookUpdateSerializer,
    CountrySerializer,
    CreatorSerializer,
    CreditManageSerializer,
    ContentRelationCreateSerializer,
    ContentRelationSerializer,
    ContentItemDetailSerializer,
    ContentItemListSerializer,
    ContentCardSerializer,
    HomeResponseSerializer,
    ContentCoverUploadSerializer,
    GameCreateSerializer,
    GameGenreSerializer,
    GameModeSerializer,
    GameUpdateSerializer,
    MovieCreateSerializer,
    MovieUpdateSerializer,
    GenreSerializer,
    PlatformSerializer,
    SeasonCreateSerializer,
    SeasonUpdateSerializer,
    SeriesManageSerializer,
    SeriesSerializer,
    TagSerializer,
)
from apps.notifications.models import Notification
from apps.notifications.serializers import NotificationSerializer
from apps.catalog.services import (
    create_book_content,
    create_content_relation,
    create_game_content,
    create_movie_content,
    create_season_content,
    clear_content_cover,
    delete_typed_content,
    set_content_cover,
    update_book_content,
    update_game_content,
    update_movie_content,
    update_season_content,
)
from apps.users.permissions import IsEditorOrAdmin, IsEditorOrAdminOrReadOnly


@extend_schema_view(
    list=extend_schema(
        parameters=[
            OpenApiParameter(
                name="q",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Partial title search (case-insensitive).",
            ),
            OpenApiParameter(
                name="type",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                enum=[
                    ContentItem.TYPE_GAME,
                    ContentItem.TYPE_MOVIE,
                    ContentItem.TYPE_BOOK,
                    ContentItem.TYPE_SEASON,
                ],
                description="Content type filter. One value per request.",
            ),
            OpenApiParameter(
                name="genre",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=(
                    "Filter by Genre ids. Supports `genre=1,2` or repeated params "
                    "`genre=1&genre=2`. Matches only content that has all specified "
                    "genre ids (AND). Available ids: `GET /api/catalog/genres/`."
                ),
            ),
            OpenApiParameter(
                name="tag",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=(
                    "Filter by Tag ids. Supports `tag=1,2` or repeated params "
                    "`tag=1&tag=2`. Matches only content that has all specified "
                    "tag ids (AND). "
                    "Can be combined with `genre`, `type`, `q`, `platform`, "
                    "`game_genre`, `mode`, rating and other catalog filters. "
                    "Available ids: `GET /api/catalog/tags/`."
                ),
            ),
            OpenApiParameter(
                name="platform",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Filter by game platform id (Platform.id).",
            ),
            OpenApiParameter(
                name="country",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Filter by country id (Country.id). Available ids: `GET /api/catalog/countries/`.",
            ),
            OpenApiParameter(
                name="game_genre",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=(
                    "Filter by GameGenre ids. Supports `game_genre=1,2` or repeated params "
                    "`game_genre=1&game_genre=2`. Available ids: "
                    "`GET /api/catalog/game-genres/`."
                ),
            ),
            OpenApiParameter(
                name="developer",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Filter by game developer id (Creator.id).",
            ),
            OpenApiParameter(
                name="mode",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                description=(
                    "Filter by GameMode ids. Supports `mode=1,2` or repeated params "
                    "`mode=1&mode=2`. Available ids: `GET /api/catalog/game-modes/`."
                ),
            ),
            OpenApiParameter(
                name="rating_min",
                type=OpenApiTypes.NUMBER,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Minimum average rating (inclusive).",
            ),
            OpenApiParameter(
                name="rating_max",
                type=OpenApiTypes.NUMBER,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Maximum average rating (inclusive).",
            ),
            OpenApiParameter(
                name="duration_minutes_min",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Movie-only: minimum duration in minutes (inclusive).",
            ),
            OpenApiParameter(
                name="duration_minutes_max",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Movie-only: maximum duration in minutes (inclusive).",
            ),
            OpenApiParameter(
                name="pages_min",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Book-only: minimum pages count (inclusive).",
            ),
            OpenApiParameter(
                name="pages_max",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Book-only: maximum pages count (inclusive).",
            ),
            OpenApiParameter(
                name="episodes_count_min",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Season-only: minimum episodes count (inclusive).",
            ),
            OpenApiParameter(
                name="episodes_count_max",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Season-only: maximum episodes count (inclusive).",
            ),
            OpenApiParameter(
                name="episode_duration_avg_min",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Season-only: minimum average episode duration (inclusive).",
            ),
            OpenApiParameter(
                name="episode_duration_avg_max",
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                required=False,
                description="Season-only: maximum average episode duration (inclusive).",
            ),
            OpenApiParameter(
                name="ordering",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=False,
                enum=[
                    "release_date",
                    "-release_date",
                    "average_rating",
                    "-average_rating",
                    "ratings_count",
                    "-ratings_count",
                ],
                description="Sort order for catalog list.",
            ),
        ]
    )
)
class ContentItemViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = (
        ContentItem.objects.all()
        .prefetch_related(
            "genres",
            "credits__creator",
            "outgoing_relations__to_content__genres",
            "incoming_relations__from_content__genres",
            "game__game_genres",
            "game__modes",
            "game__platforms",
            "game__developer",
        )
        .select_related(
            "country",
            "movie",
            "book",
            "season__series",
        )
    )
    filter_backends = (OrderingFilter,)
    ordering_fields = ("release_date", "average_rating", "ratings_count")
    ordering = ("-release_date",)

    def get_serializer_class(self):
        if self.action == "list":
            return ContentItemListSerializer
        return ContentItemDetailSerializer

    @staticmethod
    def _parse_multi_int_param(params, name: str) -> list[int]:
        values: list[int] = []
        for raw in params.getlist(name):
            for chunk in raw.split(","):
                item = chunk.strip()
                if not item:
                    continue
                if not item.isdigit():
                    raise ValidationError(
                        {
                            "code": "VALIDATION_ERROR",
                            "detail": f"Invalid `{name}` value: `{item}`. Expected integer ids.",
                        }
                    )
                values.append(int(item))
        return values

    @staticmethod
    def _parse_int_param(params, name: str) -> int | None:
        raw = params.get(name)
        if raw is None or raw == "":
            return None
        if not raw.isdigit():
            raise ValidationError(
                {
                    "code": "VALIDATION_ERROR",
                    "detail": f"Invalid `{name}` value: `{raw}`. Expected integer id.",
                }
            )
        return int(raw)

    def get_queryset(self):
        queryset = self.queryset
        params = self.request.query_params

        content_type = params.get("type")
        if content_type:
            queryset = queryset.filter(type=content_type)

        genre_ids = self._parse_multi_int_param(params, "genre")
        if genre_ids:
            for genre_id in genre_ids:
                queryset = queryset.filter(genres__id=genre_id)

        tag_ids = self._parse_multi_int_param(params, "tag")
        if tag_ids:
            for tag_id in tag_ids:
                queryset = queryset.filter(tags__id=tag_id)

        platform = self._parse_int_param(params, "platform")
        if platform:
            queryset = queryset.filter(game__platforms__id=platform)

        country = self._parse_int_param(params, "country")
        if country:
            queryset = queryset.filter(country_id=country)

        game_genre_ids = self._parse_multi_int_param(params, "game_genre")
        if game_genre_ids:
            queryset = queryset.filter(game__game_genres__id__in=game_genre_ids)

        mode_ids = self._parse_multi_int_param(params, "mode")
        if mode_ids:
            queryset = queryset.filter(game__modes__id__in=mode_ids)

        developer = self._parse_int_param(params, "developer")
        if developer:
            queryset = queryset.filter(game__developer_id=developer)

        rating_min = params.get("rating_min")
        if rating_min is not None:
            queryset = queryset.filter(average_rating__gte=rating_min)

        rating_max = params.get("rating_max")
        if rating_max is not None:
            queryset = queryset.filter(average_rating__lte=rating_max)

        q = params.get("q")
        if q:
            queryset = queryset.filter(title__icontains=q.strip())

        duration_minutes_min = self._parse_int_param(params, "duration_minutes_min")
        if duration_minutes_min is not None:
            queryset = queryset.filter(
                movie__duration_minutes__gte=duration_minutes_min
            )

        duration_minutes_max = self._parse_int_param(params, "duration_minutes_max")
        if duration_minutes_max is not None:
            queryset = queryset.filter(
                movie__duration_minutes__lte=duration_minutes_max
            )

        pages_min = self._parse_int_param(params, "pages_min")
        if pages_min is not None:
            queryset = queryset.filter(book__pages__gte=pages_min)

        pages_max = self._parse_int_param(params, "pages_max")
        if pages_max is not None:
            queryset = queryset.filter(book__pages__lte=pages_max)

        episodes_count_min = self._parse_int_param(params, "episodes_count_min")
        if episodes_count_min is not None:
            queryset = queryset.filter(season__episodes_count__gte=episodes_count_min)

        episodes_count_max = self._parse_int_param(params, "episodes_count_max")
        if episodes_count_max is not None:
            queryset = queryset.filter(season__episodes_count__lte=episodes_count_max)

        episode_duration_avg_min = self._parse_int_param(
            params, "episode_duration_avg_min"
        )
        if episode_duration_avg_min is not None:
            queryset = queryset.filter(
                season__episode_duration_avg__gte=episode_duration_avg_min
            )

        episode_duration_avg_max = self._parse_int_param(
            params, "episode_duration_avg_max"
        )
        if episode_duration_avg_max is not None:
            queryset = queryset.filter(
                season__episode_duration_avg__lte=episode_duration_avg_max
            )

        return queryset.distinct()


class HomeView(generics.GenericAPIView):
    permission_classes = (AllowAny,)
    serializer_class = HomeResponseSerializer

    RECENT_RELEASES_LIMIT = 10
    POPULAR_LIMIT = 10
    NOTIFICATIONS_PREVIEW_LIMIT = 5

    def get(self, request):
        recent_releases = ContentItem.objects.filter(
            release_date__isnull=False,
        ).order_by("-release_date", "-id")[: self.RECENT_RELEASES_LIMIT]
        popular = ContentItem.objects.order_by(
            "-average_rating",
            "-ratings_count",
            "-id",
        )[: self.POPULAR_LIMIT]

        data = {
            "recent_releases": ContentCardSerializer(recent_releases, many=True).data,
            "popular": ContentCardSerializer(popular, many=True).data,
            "recommended_for_you": [],
        }

        if request.user.is_authenticated:
            notifications_qs = Notification.objects.filter(user=request.user).order_by(
                "-created_at"
            )
            data["notifications_preview"] = NotificationSerializer(
                notifications_qs[: self.NOTIFICATIONS_PREVIEW_LIMIT],
                many=True,
            ).data
            data["unread_notifications_count"] = notifications_qs.filter(
                is_read=False
            ).count()

        return Response(data, status=status.HTTP_200_OK)


@extend_schema_view(
    list=extend_schema(auth=[{"jwtAuth": []}, {}]),
    retrieve=extend_schema(auth=[{"jwtAuth": []}, {}]),
    create=extend_schema(auth=[{"jwtAuth": []}]),
    update=extend_schema(auth=[{"jwtAuth": []}]),
    partial_update=extend_schema(auth=[{"jwtAuth": []}]),
    destroy=extend_schema(auth=[{"jwtAuth": []}]),
)
class BaseReferenceModelViewSet(viewsets.ModelViewSet):
    permission_classes = (IsEditorOrAdminOrReadOnly,)


class GenreViewSet(BaseReferenceModelViewSet):
    queryset = Genre.objects.all().order_by("id")
    serializer_class = GenreSerializer


class TagViewSet(BaseReferenceModelViewSet):
    queryset = Tag.objects.all().order_by("id")
    serializer_class = TagSerializer


class CountryViewSet(BaseReferenceModelViewSet):
    queryset = Country.objects.all().order_by("id")
    serializer_class = CountrySerializer


class PlatformViewSet(BaseReferenceModelViewSet):
    queryset = Platform.objects.all().order_by("id")
    serializer_class = PlatformSerializer


class GameGenreViewSet(BaseReferenceModelViewSet):
    queryset = GameGenre.objects.all().order_by("id")
    serializer_class = GameGenreSerializer


class GameModeViewSet(BaseReferenceModelViewSet):
    queryset = GameMode.objects.all().order_by("id")
    serializer_class = GameModeSerializer


class CreatorViewSet(BaseReferenceModelViewSet):
    queryset = Creator.objects.all().order_by("id")
    serializer_class = CreatorSerializer


class CreditViewSet(BaseReferenceModelViewSet):
    queryset = Credit.objects.select_related("content", "creator").all().order_by("id")
    serializer_class = CreditManageSerializer


class SeriesViewSet(BaseReferenceModelViewSet):
    queryset = Series.objects.select_related("country").all().order_by("id")

    def get_serializer_class(self):
        if self.action in ("list", "retrieve"):
            return SeriesSerializer
        return SeriesManageSerializer


class BaseTypedCreateView(APIView):
    permission_classes = (IsEditorOrAdmin,)
    serializer_class = None

    @extend_schema(
        responses={201: ContentItemDetailSerializer},
    )
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        content = self.create_content(serializer.validated_data)
        return Response(
            ContentItemDetailSerializer(content).data, status=status.HTTP_201_CREATED
        )

    def create_content(self, validated_data):
        raise NotImplementedError


class GameCreateView(BaseTypedCreateView):
    serializer_class = GameCreateSerializer

    def create_content(self, validated_data):
        return create_game_content(
            title=validated_data["title"],
            description=validated_data["description"],
            year=validated_data["year"],
            release_date=validated_data.get("release_date"),
            country=validated_data.get("country"),
            genre_ids=validated_data.get("genre_ids", []),
            tag_ids=validated_data.get("tag_ids", []),
            developer=validated_data.get("developer_id"),
            platform_ids=validated_data.get("platform_ids", []),
            game_genre_ids=validated_data.get("game_genre_ids", []),
            mode_ids=validated_data.get("mode_ids", []),
        )


class MovieCreateView(BaseTypedCreateView):
    serializer_class = MovieCreateSerializer

    def create_content(self, validated_data):
        return create_movie_content(
            title=validated_data["title"],
            description=validated_data["description"],
            year=validated_data["year"],
            release_date=validated_data.get("release_date"),
            country=validated_data.get("country"),
            genre_ids=validated_data.get("genre_ids", []),
            tag_ids=validated_data.get("tag_ids", []),
            duration_minutes=validated_data["duration_minutes"],
        )


class BookCreateView(BaseTypedCreateView):
    serializer_class = BookCreateSerializer

    def create_content(self, validated_data):
        return create_book_content(
            title=validated_data["title"],
            description=validated_data["description"],
            year=validated_data["year"],
            release_date=validated_data.get("release_date"),
            country=validated_data.get("country"),
            genre_ids=validated_data.get("genre_ids", []),
            tag_ids=validated_data.get("tag_ids", []),
            pages=validated_data["pages"],
        )


class SeasonCreateView(BaseTypedCreateView):
    serializer_class = SeasonCreateSerializer

    def create_content(self, validated_data):
        return create_season_content(
            series=validated_data["series"],
            title=validated_data["title"],
            description=validated_data["description"],
            year=validated_data["year"],
            release_date=validated_data.get("release_date"),
            country=validated_data.get("country"),
            genre_ids=validated_data.get("genre_ids", []),
            tag_ids=validated_data.get("tag_ids", []),
            season_number=validated_data["season_number"],
            episodes_count=validated_data["episodes_count"],
            episode_duration_avg=validated_data.get("episode_duration_avg"),
        )


class BaseTypedUpdateDeleteView(APIView):
    permission_classes = (IsEditorOrAdmin,)
    serializer_class = None
    expected_type = None

    def get_content(self, content_id: int) -> ContentItem:
        content = get_object_or_404(ContentItem, id=content_id)
        if content.type != self.expected_type:
            raise NotFound(detail="Typed endpoint does not match content type.")
        return content

    @extend_schema(
        responses={200: ContentItemDetailSerializer},
    )
    def patch(self, request, content_id: int):
        serializer = self.serializer_class(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        content = self.get_content(content_id)
        content = self.update_content(
            content=content, validated_data=serializer.validated_data
        )
        return Response(
            ContentItemDetailSerializer(content).data, status=status.HTTP_200_OK
        )

    @extend_schema(
        responses={204: None},
    )
    def delete(self, request, content_id: int):
        content = self.get_content(content_id)
        delete_typed_content(content=content)
        return Response(status=status.HTTP_204_NO_CONTENT)

    def update_content(
        self, *, content: ContentItem, validated_data: dict
    ) -> ContentItem:
        raise NotImplementedError


class GameUpdateDeleteView(BaseTypedUpdateDeleteView):
    serializer_class = GameUpdateSerializer
    expected_type = ContentItem.TYPE_GAME

    def update_content(
        self, *, content: ContentItem, validated_data: dict
    ) -> ContentItem:
        return update_game_content(content=content, validated_data=validated_data)


class MovieUpdateDeleteView(BaseTypedUpdateDeleteView):
    serializer_class = MovieUpdateSerializer
    expected_type = ContentItem.TYPE_MOVIE

    def update_content(
        self, *, content: ContentItem, validated_data: dict
    ) -> ContentItem:
        return update_movie_content(content=content, validated_data=validated_data)


class BookUpdateDeleteView(BaseTypedUpdateDeleteView):
    serializer_class = BookUpdateSerializer
    expected_type = ContentItem.TYPE_BOOK

    def update_content(
        self, *, content: ContentItem, validated_data: dict
    ) -> ContentItem:
        return update_book_content(content=content, validated_data=validated_data)


class SeasonUpdateDeleteView(BaseTypedUpdateDeleteView):
    serializer_class = SeasonUpdateSerializer
    expected_type = ContentItem.TYPE_SEASON

    def update_content(
        self, *, content: ContentItem, validated_data: dict
    ) -> ContentItem:
        return update_season_content(content=content, validated_data=validated_data)


class BaseTypedCoverView(generics.GenericAPIView):
    permission_classes = (IsEditorOrAdmin,)
    parser_classes = (MultiPartParser, FormParser)
    serializer_class = ContentCoverUploadSerializer
    expected_type = None

    def get_content(self, content_id: int) -> ContentItem:
        content = get_object_or_404(ContentItem, id=content_id)
        if content.type != self.expected_type:
            raise NotFound(detail="Typed endpoint does not match content type.")
        return content

    @extend_schema(
        request=ContentCoverUploadSerializer,
        responses={200: ContentItemDetailSerializer},
    )
    def patch(self, request, content_id: int):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        content = self.get_content(content_id)
        content = set_content_cover(
            content=content, cover_file=serializer.validated_data["cover"]
        )
        return Response(
            ContentItemDetailSerializer(content).data, status=status.HTTP_200_OK
        )

    @extend_schema(
        request=None,
        responses={200: ContentItemDetailSerializer},
    )
    def delete(self, request, content_id: int):
        content = self.get_content(content_id)
        content = clear_content_cover(content=content)
        return Response(
            ContentItemDetailSerializer(content).data, status=status.HTTP_200_OK
        )


class GameCoverView(BaseTypedCoverView):
    expected_type = ContentItem.TYPE_GAME


class MovieCoverView(BaseTypedCoverView):
    expected_type = ContentItem.TYPE_MOVIE


class BookCoverView(BaseTypedCoverView):
    expected_type = ContentItem.TYPE_BOOK


class SeasonCoverView(BaseTypedCoverView):
    expected_type = ContentItem.TYPE_SEASON


class ContentRelationCreateView(generics.GenericAPIView):
    permission_classes = (IsEditorOrAdmin,)
    serializer_class = ContentRelationCreateSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        relation = create_content_relation(
            from_content=data["from_content_id"],
            to_content=data["to_content_id"],
            relation_type=data["relation_type"],
        )
        return Response(
            ContentRelationSerializer(relation).data, status=status.HTTP_201_CREATED
        )


class ContentRelationDeleteView(generics.DestroyAPIView):
    permission_classes = (IsEditorOrAdmin,)
    queryset = ContentRelation.objects.all()
    serializer_class = ContentRelationSerializer
    lookup_url_kwarg = "relation_id"

    def destroy(self, request, *args, **kwargs):
        super().destroy(request, *args, **kwargs)
        return Response(status=status.HTTP_204_NO_CONTENT)
