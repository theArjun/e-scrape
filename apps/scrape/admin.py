from django.contrib import admin

from .models import (
    PriceHistory,
    Product,
    ProductSearchQuery,
    SearchQuery,
)


@admin.register(SearchQuery)
class SearchQueryAdmin(admin.ModelAdmin):
    list_display = ('id', 'created', 'modified', 'query')
    list_filter = ('created', 'modified')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'created',
        'modified',
        'name',
        'price',
        'description',
        'vendor',
        'link',
        'rating',
        'rating_count',
        'review_count',
        'total_results',
        'accessed_at',
        'sku',
        'asin',
        'code',
        'status',
        'ecommerce_site',
    )
    list_filter = ('created', 'modified', 'accessed_at')
    raw_id_fields = ('search_queries', )
    search_fields = ('name', )


@admin.register(ProductSearchQuery)
class ProductSearchQueryAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'search_query', 'timestamp')
    list_filter = ('product', 'search_query', 'timestamp')


@admin.register(PriceHistory)
class PriceHistoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'price', 'timestamp')
    list_filter = ('product', 'timestamp')
