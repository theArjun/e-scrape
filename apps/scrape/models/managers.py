from django.db import models


class ProductManager(models.Manager):

    def get_queryset(self):
        return super().get_queryset().filter(status='ACTIVE')

    def search_query_exists(self, query):
        return self.search_queries.filter(query=query).exists()

    def update_price(self, price):
        self.update(price=price)

    def update_rating(self, rating):
        self.update(rating=rating)

    def update_rating_count(self, rating_count):
        self.update(rating_count=rating_count)

    def update_review_count(self, review_count):
        self.update(review_count=review_count)

    def update_total_results(self, total_results):
        self.update(total_results=total_results)

    def update_description(self, description):
        self.update(description=description)

    def update_vendor(self, vendor):
        self.update(vendor=vendor)

    def update_link(self, link):
        self.update(link=link)

    def update_name(self, name):
        self.update(name=name)

    def update_sku(self, sku):
        self.update(sku=sku)

    def update_asin(self, asin):
        self.update(asin=asin)

    def update_code(self, code):
        self.update(code=code)
