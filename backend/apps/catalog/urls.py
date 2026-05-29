from django.urls import path
from rest_framework.routers import DefaultRouter

from apps.catalog.views import (
    BookCoverView,
    BookCreateView,
    BookUpdateDeleteView,
    CreatorViewSet,
    CountryViewSet,
    ContentRelationCreateView,
    ContentRelationDeleteView,
    ContentItemViewSet,
    CreditViewSet,
    GameCoverView,
    GameCreateView,
    GameGenreViewSet,
    GameModeViewSet,
    GameUpdateDeleteView,
    GenreViewSet,
    MovieCoverView,
    MovieCreateView,
    MovieUpdateDeleteView,
    PlatformViewSet,
    SeasonCoverView,
    SeasonCreateView,
    SeasonUpdateDeleteView,
    SeriesViewSet,
    TagViewSet,
)

router = DefaultRouter()
router.register("content-items", ContentItemViewSet, basename="content-item")
router.register("genres", GenreViewSet, basename="genre")
router.register("tags", TagViewSet, basename="tag")
router.register("countries", CountryViewSet, basename="country")
router.register("platforms", PlatformViewSet, basename="platform")
router.register("game-genres", GameGenreViewSet, basename="game-genre")
router.register("game-modes", GameModeViewSet, basename="game-mode")
router.register("creators", CreatorViewSet, basename="creator")
router.register("credits", CreditViewSet, basename="credit")
router.register("series", SeriesViewSet, basename="series")

urlpatterns = [
    path(
        "relations/",
        ContentRelationCreateView.as_view(),
        name="catalog-relations-create",
    ),
    path(
        "relations/<int:relation_id>/",
        ContentRelationDeleteView.as_view(),
        name="catalog-relations-delete",
    ),
    path("games/", GameCreateView.as_view(), name="catalog-games-create"),
    path(
        "games/<int:content_id>/",
        GameUpdateDeleteView.as_view(),
        name="catalog-games-update-delete",
    ),
    path(
        "games/<int:content_id>/cover/",
        GameCoverView.as_view(),
        name="catalog-games-cover",
    ),
    path("movies/", MovieCreateView.as_view(), name="catalog-movies-create"),
    path(
        "movies/<int:content_id>/",
        MovieUpdateDeleteView.as_view(),
        name="catalog-movies-update-delete",
    ),
    path(
        "movies/<int:content_id>/cover/",
        MovieCoverView.as_view(),
        name="catalog-movies-cover",
    ),
    path("books/", BookCreateView.as_view(), name="catalog-books-create"),
    path(
        "books/<int:content_id>/",
        BookUpdateDeleteView.as_view(),
        name="catalog-books-update-delete",
    ),
    path(
        "books/<int:content_id>/cover/",
        BookCoverView.as_view(),
        name="catalog-books-cover",
    ),
    path("seasons/", SeasonCreateView.as_view(), name="catalog-seasons-create"),
    path(
        "seasons/<int:content_id>/",
        SeasonUpdateDeleteView.as_view(),
        name="catalog-seasons-update-delete",
    ),
    path(
        "seasons/<int:content_id>/cover/",
        SeasonCoverView.as_view(),
        name="catalog-seasons-cover",
    ),
] + router.urls
