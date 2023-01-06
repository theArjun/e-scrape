from typing import List

from django.contrib import admin
from django.contrib.humanize.templatetags.humanize import naturaltime
from django.template.loader import get_template
from django.urls import reverse_lazy, reverse
from django.utils.safestring import mark_safe
from import_export.admin import ImportMixin, ExportActionMixin
from import_export.formats import base_formats

from core.utils.admin import EnhancedAdminMixin
from .admin_actions import search_across_daraz, search_across_sastodeal, search_across_amazon, search_across_bizbazar, \
    merge_selected
from .admin_filters import MultiHistoryExistsFilter
from .models import (
    PriceHistory,
    Product,
    ProductSearchQuery,
    SearchQuery,
    Vendor, VendorProduct, MatchedProduct, Match
)
from .resources import SearchQueryResource, ProductResource
from .views import ChartView


@admin.register(SearchQuery)
class SearchQueryAdmin(ImportMixin, EnhancedAdminMixin, admin.ModelAdmin):
    list_display = (
        'query',
        '_product_composition',
        'is_searched',
        'last_scraped_at',
    )
    list_filter = ('last_scraped_at', 'is_searched')
    ordering = ('-last_scraped_at',)
    resource_class = SearchQueryResource
    actions = (
        search_across_daraz,
        search_across_sastodeal,
        search_across_amazon,
        search_across_bizbazar,
        merge_selected,
    )

    @admin.display(description='Product Composition', ordering='query')
    def _product_composition(self, obj):

        products: List[ProductSearchQuery] = obj.product_search_queries.all()
        count = products.count()

        daraz_count = 0
        sastodeal_count = 0
        amazon_count = 0
        bizbazar_count = 0

        for search_query in products:
            product = search_query.product
            if product.ecommerce_site == 'DARAZ':
                daraz_count += 1
            elif product.ecommerce_site == 'SASTODEAL':
                sastodeal_count += 1
            elif product.ecommerce_site == 'AMAZON':
                amazon_count += 1
            elif product.ecommerce_site == 'BIZBAZAR':
                bizbazar_count += 1

        # Filter only non-zero values.
        data = {
            'DARAZ': daraz_count,
            'SASTODEAL': sastodeal_count,
            'AMAZON': amazon_count,
            'BIZBAZAR': bizbazar_count,
        }
        composition_data = {k: v for k, v in data.items() if v != 0}
        url = reverse_lazy('admin:scrape_productsearchquery_changelist'
                           ) + f'?search_query__id__exact={obj.id}'
        context = {
            'count': count,
            'url': url,
            'composition_data': composition_data,
        }
        template = get_template('components/platform_products.html')
        return mark_safe(template.render(context=context, ))

    @staticmethod
    def _used_formats():
        formats = (
            base_formats.CSV,
            base_formats.XLS,
            base_formats.XLSX,
        )
        return [f for f in formats if f().can_export()]

    def get_export_formats(self):
        return self._used_formats()

    def get_import_formats(self):
        return self._used_formats()


class ProductSearchQueryInline(admin.TabularInline):
    model = ProductSearchQuery
    extra = 0
    fields = ('search_query', 'timestamp')
    readonly_fields = (
        'search_query',
        'timestamp',
    )
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(ProductSearchQuery)
class ProductSearchQueryAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    list_display = (
        'product',
        'search_query',
        'search_index',
        '_ecommerce_site',
        'timestamp',
    )
    list_filter = (
        'timestamp',
        'search_query',
        'product__ecommerce_site',
    )
    search_fields = (
        'product__name',
        'search_query__query',
    )
    readonly_fields = ('timestamp',)
    show_change_link = True
    ordering = ('search_index',)
    date_hierarchy = 'timestamp'

    def has_add_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.order_by('-timestamp')

    def has_change_permission(self, request, obj=None):
        return False

    @admin.display(description='Site', ordering='search_query')
    def _ecommerce_site(self, obj):
        css_mappings = {
            'DEFAULT': 'success',
            'DARAZ': 'warning',
            'BIZBAZAR': 'danger',
            'AMAZON': 'primary',
            'SASTODEAL': 'info',
        }

        css = css_mappings.get(obj.product.ecommerce_site, 'DEFAULT')
        return mark_safe(
            f'<span class="badge bg-{css}">{obj.product.ecommerce_site}</span>')


class PriceHistoryInline(admin.TabularInline):
    model = PriceHistory
    extra = 0
    fields = ('price', 'timestamp')
    readonly_fields = ('price', 'timestamp')

    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Product)
class ProductAdmin(ExportActionMixin, EnhancedAdminMixin, admin.ModelAdmin):
    list_display = (
        '_unique_id',
        'name',
        'price',
        'vendor',
        '_image',
        '_chart',
        '_link',
        '_ecommerce_site',
        '_accessed_at',
    )
    list_filter = (
        'accessed_at',
        'ecommerce_site',
        'status',
    )
    search_fields = ('name',)
    inlines = [
        PriceHistoryInline,
        ProductSearchQueryInline,
    ]
    resource_class = ProductResource

    fieldsets = (
        (
            None,
            {
                'fields': (
                    'name',
                    'price',
                    'link',
                    'image_link',
                    'vendor',
                    'ecommerce_site',
                    'description',
                ),
            },
        ),
        (
            'Meta',
            {
                'fields': (
                    'sku',
                    'asin',
                    'code',
                    'status',
                ),
            },
        ),
        (
            'Rating',
            {
                'fields': (
                    'rating',
                    'rating_count',
                    'review_count',
                ),
            },
        ),
        (
            'SEO',
            {
                'fields': (
                    'meta_name',
                    'meta_description',
                    'meta_keywords',
                ),
            },
        ),
        (
            'Others',
            {
                'fields': (
                    'accessed_at',
                    'data',
                ),
            },
        ),
    )

    readonly_fields = (
        'name',
        # 'price',
        'link',
        'image_link',
        'vendor',
        'ecommerce_site',
        'description',
        'sku',
        'asin',
        'code',
        'status',
        'rating',
        'rating_count',
        'review_count',
        'meta_name',
        'meta_description',
        'meta_keywords',
        'accessed_at',
    )

    @admin.display(description='Site', ordering='ecommerce_site')
    def _ecommerce_site(self, obj):
        css_mappings = {
            'DEFAULT': 'success',
            'DARAZ': 'warning',
            'BIZBAZAR': 'danger',
            'AMAZON': 'primary',
            'SASTODEAL': 'info',
        }

        css = css_mappings.get(obj.ecommerce_site, 'DEFAULT')
        return mark_safe(
            f'<span class="badge bg-{css}">{obj.ecommerce_site}</span>')

    @admin.display(description='ID', ordering='name')
    def _unique_id(self, obj: Product):
        for code, value in obj.get_unique_id().items():
            return f'{value}'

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

    @admin.display(description='Scraped', ordering='accessed_at')
    def _accessed_at(self, obj: Product):
        return naturaltime(obj.accessed_at)

    @admin.display(description='Chart', ordering='name')
    def _chart(self, obj: Product):
        return mark_safe(
            f'<a href="{obj.id}/chart/" target="_blank"><i class="fas fa-chart-line"></i></a>'
        )

    def get_urls(self):
        from django.urls import path
        urls = super().get_urls()
        my_urls = [
            path('<int:product_id>/chart/',
                 self.admin_site.admin_view(ChartView.as_view()),
                 name='price_history_chart'),
        ]
        return my_urls + urls

    @staticmethod
    def _used_formats():
        formats = (
            base_formats.CSV,
            base_formats.XLSX,
        )
        return [f for f in formats if f().can_export()]

    def get_export_formats(self):
        return self._used_formats()


@admin.register(PriceHistory)
class PriceHistoryAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    list_display = ('product', 'price', 'timestamp')
    list_filter = ('product', 'timestamp', MultiHistoryExistsFilter)
    search_fields = ('product__name',)


@admin.register(Vendor)
class VendorAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    list_display = ('name', '_ecommerce_site', '_products',)
    list_filter = ('site',)
    search_fields = ('name',)
    readonly_fields = ('name', 'site',)

    @admin.display(description='Site', ordering='name')
    def _ecommerce_site(self, obj):
        css_mappings = {
            'DEFAULT': 'success',
            'DARAZ': 'warning',
            'BIZBAZAR': 'danger',
            'AMAZON': 'primary',
            'SASTODEAL': 'info',
        }

        css = css_mappings.get(obj.site, 'DEFAULT')
        return mark_safe(
            f'<span class="badge bg-{css}">{obj.site}</span>')

    @admin.display(description='Products', ordering='name')
    def _products(self, obj):
        count = obj.vendor_products.count()
        base_url = reverse('admin:scrape_product_changelist')
        query_param = f'?vendor__iexact={obj.name}'
        return mark_safe(
            f'<a href="{base_url}{query_param}">{count}</a>')


@admin.register(VendorProduct)
class VendorProductAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    list_display = ('vendor', 'product',)
    list_filter = ('vendor',)
    search_fields = ('vendor__name', 'product__name')
    readonly_fields = ('vendor', 'product',)


@admin.register(MatchedProduct)
class MatchedProductAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    list_display = ('product_one', 'product_two','is_vendor_match','is_brand_match')
    list_filter = ('product_one', 'product_two')
    search_fields = ('one_product__name', 'two_product__name')

@admin.register(Match)
class MatchAdmin(EnhancedAdminMixin, admin.ModelAdmin):
    list_display = ('name', 'timestamp')
    list_filter = ('name', 'timestamp')
    search_fields = ('name', 'timestamp')
