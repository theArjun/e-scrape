from datetime import timedelta

from django.utils import timezone

from import_export import resources

from .models import SearchQuery


class SearchQueryResource(resources.ModelResource):

    class Meta:
        model = SearchQuery
        fields = ('query', )
        import_id_fields = ('query', )

    def before_import_row(self, row, **kwargs):
        query = row.get('query')
        if not query:
            raise ValueError('Query is required.')
        if search_query := SearchQuery.objects.filter(query=query).first():
            return search_query
        now = timezone.now()
        three_days_ago = now - timedelta(days=3)
        return SearchQuery.objects.create(query=query,
                                          last_scraped_at=three_days_ago)
