from django.urls import path

from apps.recommendations.views import RecommendationsMeView


urlpatterns = [
    path('me/', RecommendationsMeView.as_view(), name='recommendations-me'),
]
