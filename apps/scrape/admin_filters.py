from django.contrib.admin.filters import SimpleListFilter

from scrape.models import (
    PriceHistory,
    SearchQuery,
)


class MultiHistoryExistsFilter(SimpleListFilter):
    title = 'Multi History Exists'
    parameter_name = 'multi_history_exists'

    def lookups(self, request, model_admin):
        return (
            ('1', 'Yes'),
            ('0', 'No'),
        )

    def queryset(self, request, queryset):
        # Check if there are multiple price history records for a product
        multi_product_queryset = PriceHistory.objects.none()
        single_product_queryset = PriceHistory.objects.none()
        for price_history in queryset:
            product = price_history.product
            if product.price_histories.count() > 1:
                multi_product_queryset |= PriceHistory.objects.filter(
                    product=product)
            else:
                single_product_queryset |= PriceHistory.objects.filter(
                    product=product)

        if self.value() == '1':
            return multi_product_queryset
        elif self.value() == '0':
            return single_product_queryset


class ProductExistsForSearchQuery(SimpleListFilter):
    title = 'Product Exists'
    parameter_name = 'product_exists'

    def lookups(self, request, model_admin):
        return (
            ('1', 'Yes'),
            ('0', 'No'),
        )

    def queryset(self, request, queryset):
        # Check if there are product records for a search query.
        product_queryset = SearchQuery.objects.filter(
            product_search_queries__isnull=False)
        no_product_queryset = SearchQuery.objects.filter(
            product_search_queries__isnull=True)

        if self.value() == '1':
            return product_queryset
        elif self.value() == '0':
            return no_product_queryset
