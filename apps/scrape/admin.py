from django.contrib import admin
from django.utils.safestring import mark_safe

from core.utils.admin import EnhancedAdminMixin

from .models import (
    PriceHistory,
    Product,
    ProductSearchQuery,
    SearchQuery,
)


@admin.register(SearchQuery)
class SearchQueryAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    list_display = ('created', 'query')
    list_filter = ('created', 'modified')


@admin.register(Product)
class ProductAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    list_display = (
        'modified',
        'name',
        'price',
        'vendor',
        '_link',
        'rating',
        'rating_count',
        'review_count',
        'total_results',
        'accessed_at',
        '_unique_id',
        '_ecommerce_site',
    )
    list_filter = (
        'created',
        'modified',
        'accessed_at',
        'status',
    )
    raw_id_fields = ('search_queries', )
    search_fields = ('name', )

    @admin.display(description='Ecommerce Site', ordering='ecommerce_site')
    def _ecommerce_site(self, obj):
        css_mappings = {
            'DEFAULT': 'success',
            'DARAZ': 'warning',
            'BIZBAZAR': 'danger',
            'AMAZON': 'primary',
            'SASTOBAZAR': 'info',
            'FLIPKART': 'secondary',
        }

        css = css_mappings.get(obj.ecommerce_site, 'DEFAULT')
        return mark_safe(
            f'<span class="badge bg-{css}">{obj.ecommerce_site}</span>')

    @admin.display(description='Unique ID', ordering='name')
    def _unique_id(self, obj: Product):
        for code, value in obj.get_unique_id().items():
            return f'{code.upper()} = {value}'

    @admin.display(description='Link', ordering='name')
    def _link(self, obj: Product):
        return mark_safe(
            f'<a href="{obj.link}" target="_blank"><i class="fas fa-link"></i></a>'
        )


@admin.register(ProductSearchQuery)
class ProductSearchQueryAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    list_display = ('product', 'search_query', 'timestamp')
    list_filter = ('product', 'search_query', 'timestamp')


@admin.register(PriceHistory)
class PriceHistoryAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    list_display = ('product', 'price', 'timestamp')
    list_filter = ('product', 'timestamp')
