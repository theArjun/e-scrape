from django.contrib import admin
from django.contrib.humanize.templatetags.humanize import naturaltime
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
        'name',
        'price',
        'vendor',
        '_link',
        '_rating',
        'total_results',
        '_unique_id',
        '_image',
        '_ecommerce_site',
        '_accessed_at',
    )
    list_filter = (
        'accessed_at',
        'ecommerce_site',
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

    @admin.display(description='Image', ordering='name')
    def _image(self, obj: Product):
        return mark_safe(
            f'<img src="{obj.image_link}" width="30" height="30" />')

    @admin.display(description='Rating', ordering='rating')
    def _rating(self, obj: Product):
        return f'{obj.rating} ({obj.rating_count})'

    @admin.display(description='Accessed', ordering='accessed_at')
    def _accessed_at(self, obj: Product):
        return naturaltime(obj.accessed_at)


@admin.register(ProductSearchQuery)
class ProductSearchQueryAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    list_display = ('product', 'search_query', 'timestamp')
    list_filter = ('product', 'search_query', 'timestamp')


@admin.register(PriceHistory)
class PriceHistoryAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    list_display = ('product', 'price', 'timestamp')
    list_filter = ('product', 'timestamp')
