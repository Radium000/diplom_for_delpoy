from django.db.models import Avg, Count

from apps.catalog.models import ContentItem
from apps.library.models import UserItem


def recalculate_content_rating(*, content: ContentItem) -> ContentItem:
    aggregate = UserItem.objects.filter(content=content, rating__isnull=False).aggregate(
        average_rating=Avg('rating'),
        ratings_count=Count('id'),
    )
    content.average_rating = aggregate['average_rating'] or 0
    content.ratings_count = aggregate['ratings_count'] or 0
    content.save(update_fields=['average_rating', 'ratings_count', 'updated_at'])
    return content
