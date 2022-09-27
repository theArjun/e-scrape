from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel
from .exceptions import ProductException


class SearchQuery(TimeStampedModel):
    query = models.CharField(max_length=255, unique=True)

    class Meta:
        verbose_name = _('Search Query')
        verbose_name_plural = _('Search Queries')

    def __str__(self):
        return self.query


class Product(TimeStampedModel):

    class ProductStatus(models.TextChoices):
        ACTIVE = 'ACTIVE', _('Active')
        INACTIVE = 'INACTIVE', _('Inactive')

    class EcommerceSite(models.TextChoices):

        DEFAULT = 'DEFAULT', _('Default')

        DARAZ = 'DARAZ', _('Daraz')
        BIZBAZAR = 'BIZBAZAR', _('BizBazaar')
        SASTOBAZAR = 'SASTOBAZAR', _('SastoBazaar')
        AMAZON = 'AMAZON', _('Amazon')
        FLIPKART = 'FLIPKART', _('Flipkart')

    name = models.CharField(max_length=255, verbose_name=_('Name'))
    price = models.CharField(max_length=255, verbose_name=_('Price'))
    description = models.TextField(verbose_name=_('Description'))
    vendor = models.CharField(max_length=255, verbose_name=_('Vendor'))
    link = models.CharField(max_length=255, verbose_name=_('Link'))
    rating = models.CharField(max_length=255, verbose_name=_('Rating'))
    rating_count = models.CharField(max_length=255,
                                    verbose_name=_('Rating Count'))
    review_count = models.IntegerField(verbose_name=_('Review Count'))
    total_results = models.IntegerField(verbose_name=_('Total Results'))
    accessed_at = models.DateTimeField(auto_now_add=True,
                                       verbose_name=_('Timestamp'))
    search_queries = models.ManyToManyField(
        SearchQuery,
        through='ProductSearchQuery',
        verbose_name=_('Search Queries'),
    )
    sku = models.CharField(max_length=255, verbose_name=_('SKU'), unique=True, null=True, blank=True)
    asin = models.CharField(max_length=255, verbose_name=_('ASIN'), unique=True, null=True, blank=True)
    code = models.CharField(max_length=255, verbose_name=_('Code'), unique=True, null=True, blank=True)

    status = models.CharField(
        max_length=10,
        choices=ProductStatus.choices,
        default=ProductStatus.ACTIVE,
        verbose_name=_('Status')
    )
    ecommerce_site = models.CharField(
        max_length=10,
        choices=EcommerceSite.choices,
        default=EcommerceSite.DEFAULT,
        verbose_name=_('Ecommerce Site')
    )

    class Meta:
        verbose_name = _('Product')
        verbose_name_plural = _('Products')
        ordering = ['-accessed_at']

    def __str__(self):
        return self.name

    def clean(self):
        # Any of the SKU, ASIN or Code is required.
        if not any([self.sku, self.asin, self.code]):
            raise ProductException('SKU, ASIN or Code is required.')

    def get_unique_id(self):
        if self.asin:
            return {'asin': self.asin}
        elif self.sku:
            return {'sku': self.sku}
        elif self.code:
            return {'code': self.code}
        else:
            return {'NA': 'NA'}

    @classmethod
    def already_exists(cls, asin=None, sku=None, code=None):
        if asin:
            return cls.objects.filter(asin=asin).exists()
        elif sku:
            return cls.objects.filter(sku=sku).exists()
        elif code:
            return cls.objects.filter(code=code).exists()
        return False

    @classmethod
    def get_product(cls, asin=None, sku=None, code=None):
        if asin:
            return cls.objects.filter(asin=asin).first()
        elif sku:
            return cls.objects.filter(sku=sku).first()
        elif code:
            return cls.objects.filter(code=code).first()
        return None

    def search_query_exists(self, query):
        return self.search_queries.filter(query=query).exists()

    def update_price(self, price):
        self.price = price
        self.save()

    def update_rating(self, rating):
        self.rating = rating
        self.save()

    def update_rating_count(self, rating_count):
        self.rating_count = rating_count
        self.save()

    def update_review_count(self, review_count):
        self.review_count = review_count
        self.save()

    def update_total_results(self, total_results):
        self.total_results = total_results
        self.save()

    def update_description(self, description):
        self.description = description
        self.save()

    def update_vendor(self, vendor):
        self.vendor = vendor
        self.save()

    def update_link(self, link):
        self.link = link
        self.save()

    def update_name(self, name):
        self.name = name
        self.save()

    def update_sku(self, sku):
        self.sku = sku
        self.save()

    def update_asin(self, asin):
        self.asin = asin
        self.save()

    def update_code(self, code):
        self.code = code
        self.save()


class ProductSearchQuery(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    search_query = models.ForeignKey(SearchQuery, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Product Search Query')
        verbose_name_plural = _('Product Search Queries')

    def __str__(self):
        return f'{self.product} - {self.search_query}'


class PriceHistory(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    price = models.CharField(max_length=255, verbose_name=_('Price'))
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Price History')
        verbose_name_plural = _('Price Histories')

    def __str__(self):
        return f'{self.product} - {self.price} - {self.timestamp}'
