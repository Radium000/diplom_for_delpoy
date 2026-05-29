from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.recommendations.serializers import (
    RecommendationsResponseSerializer,
    serialize_recommendation_block,
)
from apps.recommendations.services import (
    SOURCE_COLLABORATIVE,
    SOURCE_CONTENT_BASED,
    SOURCE_RELATIONS,
    build_recommendation_blocks_for_user,
    collect_recommended_content,
)


class RecommendationsMeView(generics.GenericAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = RecommendationsResponseSerializer

    def get(self, request):
        if not request.user.is_premium:
            return Response(
                {
                    'code': 'PREMIUM_REQUIRED',
                    'detail': 'Premium subscription is required for recommendations.',
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        blocks = build_recommendation_blocks_for_user(user=request.user)
        content_by_id = collect_recommended_content(blocks)
        payload = {
            SOURCE_COLLABORATIVE: serialize_recommendation_block(
                block=blocks[SOURCE_COLLABORATIVE],
                content_by_id=content_by_id,
            ),
            SOURCE_CONTENT_BASED: serialize_recommendation_block(
                block=blocks[SOURCE_CONTENT_BASED],
                content_by_id=content_by_id,
            ),
            SOURCE_RELATIONS: serialize_recommendation_block(
                block=blocks[SOURCE_RELATIONS],
                content_by_id=content_by_id,
            ),
        }
        return Response(payload, status=status.HTTP_200_OK)
