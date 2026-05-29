from django.db import IntegrityError, transaction
from django.db.models import Q
from rest_framework.serializers import ValidationError

from apps.catalog.models import Book, ContentItem, ContentRelation, Game, Movie, Season, Series


@transaction.atomic
def create_game_content(
    *,
    title: str,
    description: str,
    year: int,
    release_date,
    country,
    genre_ids,
    tag_ids,
    developer,
    platform_ids,
    game_genre_ids,
    mode_ids,
) -> ContentItem:
    content = ContentItem.objects.create(
        title=title,
        description=description,
        type=ContentItem.TYPE_GAME,
        year=year,
        release_date=release_date,
        country=country,
    )
    content.genres.set(genre_ids)
    content.tags.set(tag_ids)

    game = Game.objects.create(content=content, developer=developer)
    game.platforms.set(platform_ids)
    game.game_genres.set(game_genre_ids)
    game.modes.set(mode_ids)
    return content


@transaction.atomic
def create_movie_content(
    *,
    title: str,
    description: str,
    year: int,
    release_date,
    country,
    genre_ids,
    tag_ids,
    duration_minutes: int,
) -> ContentItem:
    content = ContentItem.objects.create(
        title=title,
        description=description,
        type=ContentItem.TYPE_MOVIE,
        year=year,
        release_date=release_date,
        country=country,
    )
    content.genres.set(genre_ids)
    content.tags.set(tag_ids)
    Movie.objects.create(content=content, duration_minutes=duration_minutes)
    return content


@transaction.atomic
def create_book_content(
    *,
    title: str,
    description: str,
    year: int,
    release_date,
    country,
    genre_ids,
    tag_ids,
    pages: int,
) -> ContentItem:
    content = ContentItem.objects.create(
        title=title,
        description=description,
        type=ContentItem.TYPE_BOOK,
        year=year,
        release_date=release_date,
        country=country,
    )
    content.genres.set(genre_ids)
    content.tags.set(tag_ids)
    Book.objects.create(content=content, pages=pages)
    return content


@transaction.atomic
def create_series_root(
    *,
    title: str,
    original_title: str | None = None,
    description: str | None = None,
    country=None,
    cover=None,
) -> Series:
    return Series.objects.create(
        title=title,
        original_title=original_title,
        description=description,
        country=country,
        cover=cover,
    )


@transaction.atomic
def update_series_root(*, series: Series, validated_data: dict) -> Series:
    for field in ('title', 'original_title', 'description', 'country'):
        if field in validated_data:
            setattr(series, field, validated_data[field])
    if 'cover' in validated_data:
        series.cover = validated_data['cover']
    series.save()
    return series


@transaction.atomic
def create_season_content(
    *,
    series: Series,
    title: str,
    description: str,
    year: int,
    release_date,
    country,
    genre_ids,
    tag_ids,
    season_number: int,
    episodes_count: int,
    episode_duration_avg: int | None,
) -> ContentItem:
    content = ContentItem.objects.create(
        title=title,
        description=description,
        type=ContentItem.TYPE_SEASON,
        year=year,
        release_date=release_date,
        country=country,
    )
    content.genres.set(genre_ids)
    content.tags.set(tag_ids)
    Season.objects.create(
        content=content,
        series=series,
        season_number=season_number,
        episodes_count=episodes_count,
        episode_duration_avg=episode_duration_avg,
    )
    return content


def _update_base_content_fields(content: ContentItem, validated_data: dict) -> None:
    for field in ('title', 'description', 'year', 'release_date', 'country'):
        if field in validated_data:
            setattr(content, field, validated_data[field])
    if 'genre_ids' in validated_data:
        content.genres.set(validated_data['genre_ids'])
    if 'tag_ids' in validated_data:
        content.tags.set(validated_data['tag_ids'])
    content.save()


@transaction.atomic
def update_game_content(*, content: ContentItem, validated_data: dict) -> ContentItem:
    _update_base_content_fields(content, validated_data)
    game = content.game
    if 'developer_id' in validated_data:
        game.developer = validated_data['developer_id']
        game.save(update_fields=['developer', 'updated_at'])
    if 'platform_ids' in validated_data:
        game.platforms.set(validated_data['platform_ids'])
    if 'game_genre_ids' in validated_data:
        game.game_genres.set(validated_data['game_genre_ids'])
    if 'mode_ids' in validated_data:
        game.modes.set(validated_data['mode_ids'])
    return content


@transaction.atomic
def update_movie_content(*, content: ContentItem, validated_data: dict) -> ContentItem:
    _update_base_content_fields(content, validated_data)
    movie = content.movie
    if 'duration_minutes' in validated_data:
        movie.duration_minutes = validated_data['duration_minutes']
        movie.save(update_fields=['duration_minutes', 'updated_at'])
    return content


@transaction.atomic
def update_book_content(*, content: ContentItem, validated_data: dict) -> ContentItem:
    _update_base_content_fields(content, validated_data)
    book = content.book
    if 'pages' in validated_data:
        book.pages = validated_data['pages']
        book.save(update_fields=['pages', 'updated_at'])
    return content


@transaction.atomic
def update_season_content(*, content: ContentItem, validated_data: dict) -> ContentItem:
    _update_base_content_fields(content, validated_data)
    season = content.season
    update_fields = ['updated_at']
    if 'series' in validated_data:
        season.series = validated_data['series']
        update_fields.append('series')
    if 'season_number' in validated_data:
        season.season_number = validated_data['season_number']
        update_fields.append('season_number')
    if 'episodes_count' in validated_data:
        season.episodes_count = validated_data['episodes_count']
        update_fields.append('episodes_count')
    if 'episode_duration_avg' in validated_data:
        season.episode_duration_avg = validated_data['episode_duration_avg']
        update_fields.append('episode_duration_avg')
    season.save(update_fields=update_fields)
    return content


create_series_content = create_season_content
update_series_content = update_season_content


@transaction.atomic
def delete_typed_content(*, content: ContentItem) -> None:
    content.delete()


def set_content_cover(*, content: ContentItem, cover_file) -> ContentItem:
    content.cover = cover_file
    content.save(update_fields=['cover', 'updated_at'])
    return content


def clear_content_cover(*, content: ContentItem) -> ContentItem:
    if content.cover:
        content.cover.delete(save=False)
    content.cover = None
    content.save(update_fields=['cover', 'updated_at'])
    return content


def _normalize_relation_direction(
    *,
    from_content: ContentItem,
    to_content: ContentItem,
    relation_type: str,
) -> tuple[ContentItem, ContentItem, str]:
    if relation_type == ContentRelation.TYPE_PREQUEL:
        return to_content, from_content, ContentRelation.TYPE_SEQUEL
    return from_content, to_content, relation_type


@transaction.atomic
def create_content_relation(
    *,
    from_content: ContentItem,
    to_content: ContentItem,
    relation_type: str,
) -> ContentRelation:
    if from_content == to_content:
        raise ValidationError('from_content and to_content must be different.')

    from_content, to_content, relation_type = _normalize_relation_direction(
        from_content=from_content,
        to_content=to_content,
        relation_type=relation_type,
    )

    duplicate_filter = Q(
        from_content=from_content,
        to_content=to_content,
        relation_type=relation_type,
    )
    if relation_type in ContentRelation.SYMMETRIC_TYPES:
        duplicate_filter |= Q(
            from_content=to_content,
            to_content=from_content,
            relation_type=relation_type,
        )

    if ContentRelation.objects.filter(duplicate_filter).exists():
        raise ValidationError('Relation already exists.')

    try:
        return ContentRelation.objects.create(
            from_content=from_content,
            to_content=to_content,
            relation_type=relation_type,
        )
    except IntegrityError as exc:
        raise ValidationError('Relation already exists or invalid relation.') from exc
