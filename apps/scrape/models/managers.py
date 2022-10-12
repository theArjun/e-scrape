from django.db import models


class ProductManager(models.Manager):

    def get_queryset(self):
        return super().get_queryset().filter(status='ACTIVE')

    def search_query_exists(self, query):
        return self.search_queries.filter(query=query).exists()
