from django.urls import path

from . import views


app_name = 'scrape'

urlpatterns = [
    path('', views.ProductSearchView.as_view(), name='product_search'),
]
