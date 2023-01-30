from django.urls import path

from . import views
from rest_framework import routers
from django.urls import include

router = routers.DefaultRouter()
router.register('match-data',views.MatchViewSet)


app_name = 'scrape'

urlpatterns = [
    path('chart/data/<int:product_id>/',
         views.ChartDataAPIView.as_view(),
         name='chart_data'),
    path('', views.ProductSearchView.as_view(), name='product_search'),
    path('match/<int:id>/change/', views.MatchView.as_view(), name = 'match'),
    path('', include(router.urls))
]
