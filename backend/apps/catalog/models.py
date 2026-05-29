from django.db import models


class ContentItem(models.Model):
    TYPE_GAME = 'game'
    TYPE_MOVIE = 'movie'
    TYPE_BOOK = 'book'
    TYPE_SEASON = 'season'
    TYPE_SERIES = TYPE_SEASON

    TYPE_CHOICES = (
        (TYPE_GAME, 'Game'),
        (TYPE_MOVIE, 'Movie'),
        (TYPE_BOOK, 'Book'),
        (TYPE_SEASON, 'Season'),
    )

    title = models.CharField(max_length=255)
    description = models.TextField()
    type = models.CharField(max_length=16, choices=TYPE_CHOICES)
    year = models.IntegerField()
    release_date = models.DateField(null=True, blank=True)
    country = models.ForeignKey('Country', on_delete=models.SET_NULL, null=True, blank=True)
    average_rating = models.FloatField(default=0)
    ratings_count = models.IntegerField(default=0)
    cover = models.FileField(upload_to='content_covers/', null=True, blank=True)
    genres = models.ManyToManyField('Genre', through='ContentGenre', related_name='content_items')
    tags = models.ManyToManyField('Tag', through='ContentTag', related_name='content_items')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class ExternalContentMapping(models.Model):
    SOURCE_TMDB = 'tmdb'
    SOURCE_RAWG = 'rawg'
    SOURCE_HARDCOVER = 'hardcover'
    SOURCE_GOOGLE_BOOKS = 'google_books'
    SOURCE_OPEN_LIBRARY = 'open_library'

    SOURCE_CHOICES = (
        (SOURCE_TMDB, 'TMDb'),
        (SOURCE_RAWG, 'RAWG'),
        (SOURCE_HARDCOVER, 'Hardcover'),
        (SOURCE_GOOGLE_BOOKS, 'Google Books'),
        (SOURCE_OPEN_LIBRARY, 'Open Library'),
    )

    source = models.CharField(max_length=32, choices=SOURCE_CHOICES)
    external_id = models.CharField(max_length=255)
    content_item = models.ForeignKey(
        ContentItem,
        on_delete=models.CASCADE,
        related_name='external_mappings',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('source', 'external_id'),
                name='uniq_external_content_source_id',
            ),
        ]


class Genre(models.Model):
    name = models.CharField(max_length=128, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Tag(models.Model):
    name = models.CharField(max_length=128, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Country(models.Model):
    name = models.CharField(max_length=128, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Platform(models.Model):
    name = models.CharField(max_length=128, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Creator(models.Model):
    TYPE_PERSON = 'person'
    TYPE_COMPANY = 'company'
    TYPE_CHOICES = (
        (TYPE_PERSON, 'Person'),
        (TYPE_COMPANY, 'Company'),
    )

    name = models.CharField(max_length=255)
    type = models.CharField(max_length=16, choices=TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Credit(models.Model):
    content = models.ForeignKey(ContentItem, on_delete=models.CASCADE, related_name='credits')
    creator = models.ForeignKey(Creator, on_delete=models.CASCADE, related_name='credits')
    role = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class ContentRelation(models.Model):
    TYPE_SEQUEL = 'sequel'
    TYPE_PREQUEL = 'prequel'
    TYPE_SAME_UNIVERSE = 'same_universe'
    TYPE_ADAPTATION = 'adaptation'
    TYPE_PART_OF_FRANCHISE = 'part_of_franchise'
    SYMMETRIC_TYPES = (TYPE_SAME_UNIVERSE, TYPE_PART_OF_FRANCHISE)

    TYPE_CHOICES = (
        (TYPE_SEQUEL, 'Sequel'),
        (TYPE_SAME_UNIVERSE, 'Same Universe'),
        (TYPE_ADAPTATION, 'Adaptation'),
        (TYPE_PART_OF_FRANCHISE, 'Part Of Franchise'),
    )

    from_content = models.ForeignKey(
        ContentItem,
        on_delete=models.CASCADE,
        related_name='outgoing_relations',
    )
    to_content = models.ForeignKey(
        ContentItem,
        on_delete=models.CASCADE,
        related_name='incoming_relations',
    )
    relation_type = models.CharField(max_length=32, choices=TYPE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_bidirectional(self):
        return self.relation_type in self.SYMMETRIC_TYPES

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('from_content', 'to_content', 'relation_type'),
                name='uniq_content_relation',
            ),
            models.CheckConstraint(
                condition=~models.Q(from_content=models.F('to_content')),
                name='check_content_relation_not_self',
            ),
        ]


class ContentGenre(models.Model):
    content = models.ForeignKey(ContentItem, on_delete=models.CASCADE)
    genre = models.ForeignKey(Genre, on_delete=models.CASCADE)

    class Meta:
        db_table = 'content_genres'
        constraints = [
            models.UniqueConstraint(fields=('content', 'genre'), name='uniq_content_genre'),
        ]


class ContentTag(models.Model):
    content = models.ForeignKey(ContentItem, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE)

    class Meta:
        db_table = 'content_tags'
        constraints = [
            models.UniqueConstraint(fields=('content', 'tag'), name='uniq_content_tag'),
        ]


class GameGenre(models.Model):
    name = models.CharField(max_length=128, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class GameMode(models.Model):
    name = models.CharField(max_length=128, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Game(models.Model):
    content = models.OneToOneField(ContentItem, on_delete=models.CASCADE, related_name='game')
    developer = models.ForeignKey(Creator, on_delete=models.CASCADE, null=True, blank=True)
    game_genres = models.ManyToManyField(GameGenre, through='GameGameGenre', related_name='games')
    modes = models.ManyToManyField(GameMode, through='GameModeMembership', related_name='games')
    platforms = models.ManyToManyField(Platform, through='GamePlatform', related_name='games')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class GameGameGenre(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    game_genre = models.ForeignKey(GameGenre, on_delete=models.CASCADE)

    class Meta:
        db_table = 'game_game_genres'
        constraints = [
            models.UniqueConstraint(fields=('game', 'game_genre'), name='uniq_game_game_genre'),
        ]


class GameModeMembership(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    mode = models.ForeignKey(GameMode, on_delete=models.CASCADE)

    class Meta:
        db_table = 'game_modes'
        constraints = [
            models.UniqueConstraint(fields=('game', 'mode'), name='uniq_game_mode'),
        ]


class GamePlatform(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE)
    platform = models.ForeignKey(Platform, on_delete=models.CASCADE)

    class Meta:
        db_table = 'game_platforms'
        constraints = [
            models.UniqueConstraint(fields=('game', 'platform'), name='uniq_game_platform'),
        ]


class Movie(models.Model):
    content = models.OneToOneField(ContentItem, on_delete=models.CASCADE, related_name='movie')
    duration_minutes = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Book(models.Model):
    content = models.OneToOneField(ContentItem, on_delete=models.CASCADE, related_name='book')
    pages = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Series(models.Model):
    title = models.CharField(max_length=255)
    original_title = models.CharField(max_length=255, null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    country = models.ForeignKey('Country', on_delete=models.SET_NULL, null=True, blank=True)
    cover = models.FileField(upload_to='series_covers/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Season(models.Model):
    content = models.OneToOneField(ContentItem, on_delete=models.CASCADE, related_name='season')
    series = models.ForeignKey(Series, on_delete=models.CASCADE, related_name='seasons')
    season_number = models.IntegerField()
    episodes_count = models.IntegerField()
    episode_duration_avg = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=('series', 'season_number'), name='uniq_series_season_number'),
        ]
