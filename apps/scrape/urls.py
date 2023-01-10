from django.urls import path

from . import views


app_name = 'scrape'

urlpatterns = [
    path('chart/data/<int:product_id>/',
         views.ChartDataAPIView.as_view(),
         name='chart_data'),
    path('', views.ProductSearchView.as_view(), name='product_search'),
    path('match/<int:id>', views.MatchView.as_view(), name = 'match'),
]
