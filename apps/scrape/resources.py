from import_export import resources

from .models import SearchQuery, Product


class SearchQueryResource(resources.ModelResource):
    class Meta:
        model = SearchQuery
        fields = ('query',)
        import_id_fields = ('query',)

    def before_import_row(self, row, **kwargs):
        # sourcery skip: assign-if-exp, reintroduce-else, swap-if-else-branches, use-named-expression
        query = row.get('query')
        if not query:
            raise ValueError('Query is required.')
        if search_query := SearchQuery.objects.filter(query=query).first():
            return search_query
        return SearchQuery.objects.create(query=query)


class ProductResource(resources.ModelResource):
    unique_id = resources.Field(attribute='get_unique_id', column_name='Unique ID')

    @staticmethod
    def get_unique_id(product: Product):
        return product.get_unique_id()

    class Meta:
        model = Product
        fields = ('name', 'price', 'ecommerce_site', 'unique_id', 'vendor', 'rating', 'rating_count', 'link',)
