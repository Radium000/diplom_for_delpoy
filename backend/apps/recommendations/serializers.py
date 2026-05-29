from rest_framework import serializers

from apps.catalog.serializers import ContentCardSerializer
from apps.recommendations.services import RecommendationBlock


class RecommendationItemSerializer(serializers.Serializer):
    content = ContentCardSerializer()
    score = serializers.FloatField()
    reason = serializers.CharField()
    source = serializers.CharField()


class RecommendationBlockSerializer(serializers.Serializer):
    title = serializers.CharField()
    status = serializers.CharField()
    items = RecommendationItemSerializer(many=True)


class RecommendationsResponseSerializer(serializers.Serializer):
    collaborative = RecommendationBlockSerializer()
    content_based = RecommendationBlockSerializer()
    relations = RecommendationBlockSerializer()


def serialize_recommendation_block(
    *,
    block: RecommendationBlock,
    content_by_id: dict,
) -> dict:
    items = []
    for item in block.items:
        content = content_by_id.get(item.content_id)
        if content is None:
            continue
        items.append(
            {
                'content': ContentCardSerializer(content).data,
                'score': round(item.score, 6),
                'reason': item.reason,
                'source': item.source,
            }
        )
    return {
        'title': block.title,
        'status': block.status,
        'items': items,
    }
