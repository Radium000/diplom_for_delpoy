from django.contrib import admin

from apps.catalog.models import (
    Book,
    Country,
    ContentRelation,
    ContentGenre,
    ContentItem,
    Creator,
    Credit,
    Game,
    GameGameGenre,
    GameGenre,
    GameMode,
    GameModeMembership,
    GamePlatform,
    Genre,
    Movie,
    Platform,
    Season,
    Series,
    Tag,
    ContentTag,
)


@admin.register(ContentItem)
class ContentItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'type', 'release_date', 'average_rating', 'ratings_count')
    list_filter = ('type',)
    search_fields = ('title',)


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Platform)
class PlatformAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Creator)
class CreatorAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'type')
    list_filter = ('type',)
    search_fields = ('name',)


@admin.register(Credit)
class CreditAdmin(admin.ModelAdmin):
    list_display = ('id', 'content', 'creator', 'role')
    search_fields = ('role', 'content__title', 'creator__name')


@admin.register(ContentGenre)
class ContentGenreAdmin(admin.ModelAdmin):
    list_display = ('id', 'content', 'genre')


@admin.register(ContentTag)
class ContentTagAdmin(admin.ModelAdmin):
    list_display = ('id', 'content', 'tag')


@admin.register(ContentRelation)
class ContentRelationAdmin(admin.ModelAdmin):
    list_display = ('id', 'from_content', 'to_content', 'relation_type')
    list_filter = ('relation_type',)


@admin.register(GameGenre)
class GameGenreAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(GameMode)
class GameModeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ('id', 'content', 'developer', 'created_at')
    search_fields = ('content__title', 'developer__name')


@admin.register(GameGameGenre)
class GameGameGenreAdmin(admin.ModelAdmin):
    list_display = ('id', 'game', 'game_genre')


@admin.register(GameModeMembership)
class GameModeMembershipAdmin(admin.ModelAdmin):
    list_display = ('id', 'game', 'mode')


@admin.register(GamePlatform)
class GamePlatformAdmin(admin.ModelAdmin):
    list_display = ('id', 'game', 'platform')


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('id', 'content', 'duration_minutes')


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('id', 'content', 'pages')


@admin.register(Series)
class SeriesAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'original_title', 'country')
    search_fields = ('title', 'original_title')


@admin.register(Season)
class SeasonAdmin(admin.ModelAdmin):
    list_display = ('id', 'content', 'series', 'season_number', 'episodes_count', 'episode_duration_avg')
    search_fields = ('content__title', 'series__title')
