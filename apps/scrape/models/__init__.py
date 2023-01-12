from typing import List

from django.apps import apps
from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel
from django.urls import reverse

from ..exceptions import ProductException
from ._mixins import ScrapeMixin
from .managers import ProductManager
from django.utils import timezone

from .vendor import Vendor, VendorProduct


class SearchQuery(TimeStampedModel):
    query = models.CharField(max_length=255, unique=True)
    last_scraped_at = models.DateTimeField(null=True, blank=True)
    is_searched = models.BooleanField(default=False)

    class Meta:
        verbose_name = _('Query')
        verbose_name_plural = _('Queries')

    def __str__(self):
        return self.query

    def update_last_scraped(self):
        self.last_scraped_at = timezone.now()
        self.save()

    def merge_with_other_query(self, other_queries):
        ProductSearchQueryModel = apps.get_model('scrape', 'ProductSearchQuery')
        for other_query in other_queries:
            product_search_queries: List[
                ProductSearchQueryModel] = ProductSearchQueryModel.objects.filter(
                search_query=other_query)
            for product_search_query in product_search_queries:
                product_search_query.search_query = self
                product_search_query.save()
            other_query.delete()
        self.save()


class Product(ScrapeMixin, TimeStampedModel):
    class ProductStatus(models.TextChoices):
        ACTIVE = 'ACTIVE', _('Active')
        INACTIVE = 'INACTIVE', _('Inactive')

    class EcommerceSite(models.TextChoices):

        DEFAULT = 'DEFAULT', _('Default')

        DARAZ = 'DARAZ', _('Daraz')
        BIZBAZAR = 'BIZBAZAR', _('BizBazar')
        SASTODEAL = 'SASTODEAL', _('SastoDeal')
        AMAZON = 'AMAZON', _('Amazon')

    # General Fields
    name = models.TextField(verbose_name=_('Name'))
    price = models.FloatField(max_length=255, verbose_name=_('Price'))
    link = models.TextField(verbose_name=_('Link'))
    image_link = models.CharField(_('Image Link'), null=True, blank=True, max_length=500)
    vendor = models.TextField(verbose_name=_('Vendor'))
    brand = models.TextField(verbose_name=_('Brand'), null=True)
    description = models.TextField(verbose_name=_('Description'), null=True, blank=True)
    ecommerce_site = models.CharField(max_length=10,
                                      choices=EcommerceSite.choices,
                                      default=EcommerceSite.DEFAULT,
                                      verbose_name=_('Ecommerce Site'))

    # Meta Fields
    sku = models.CharField(max_length=255, verbose_name=_('SKU'), unique=True, null=True, blank=True)
    asin = models.CharField(max_length=255, verbose_name=_('ASIN'), unique=True, null=True, blank=True)
    code = models.CharField(max_length=255, verbose_name=_('Code'), unique=True, null=True, blank=True)
    status = models.CharField(max_length=10,
                              choices=ProductStatus.choices,
                              default=ProductStatus.ACTIVE,
                              verbose_name=_('Status'))
    # Rating Fields
    rating = models.CharField(max_length=255, verbose_name=_('Rating'), null=True, blank=True)
    rating_count = models.CharField(max_length=255,
                                    verbose_name=_('Rating Count'), null=True, blank=True)
    review_count = models.IntegerField(verbose_name=_('Review Count'), null=True, blank=True)

    # SEO Fields
    meta_name = models.TextField(verbose_name=_('Meta Name'), null=True, blank=True)
    meta_description = models.TextField(verbose_name=_('Meta Description'), null=True, blank=True)
    meta_keywords = models.TextField(verbose_name=_('Meta Keywords'), null=True, blank=True)

    # Misc
    accessed_at = models.DateTimeField(auto_now_add=True,
                                       verbose_name=_('Timestamp'))
    data = models.TextField(verbose_name=_('Data'), null=True, blank=True)
    objects = ProductManager()

    class Meta:
        verbose_name = _('Product')
        verbose_name_plural = _('Products')
        ordering = ['-accessed_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.clean()
        first_save = self.pk is None
        super().save(*args, **kwargs)
        self.update_price_history(first_save=first_save)

    def clean(self):
        super().clean()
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

    def update_unique_id(self, unique_id):
        if self.ecommerce_site == self.EcommerceSite.DARAZ:
            self.sku = unique_id
            self.save()
        elif self.ecommerce_site == self.EcommerceSite.AMAZON:
            self.asin = unique_id
            self.save()
        elif self.ecommerce_site == self.EcommerceSite.BIZBAZAR:
            self.code = unique_id
            self.save()
        elif self.ecommerce_site == self.EcommerceSite.SASTODEAL:
            self.sku = unique_id
            self.save()
        else:
            raise ProductException('Unknown Ecommerce Site.')

    def update_price_history(self, first_save=False, price_changed=False):
        if first_save or price_changed:
            PriceHistoryModel = apps.get_model(app_label='scrape',
                                               model_name='PriceHistory')
            PriceHistoryModel.objects.create(
                product=self,
                price=self.price,
            )


class ProductSearchQuery(models.Model):
    product = models.ForeignKey('scrape.Product',
                                on_delete=models.CASCADE,
                                related_name='product_search_queries',
                                related_query_name='product_search_queries')
    search_query = models.ForeignKey('scrape.SearchQuery',
                                     on_delete=models.CASCADE,
                                     related_name='product_search_queries')
    search_index = models.IntegerField(verbose_name=_('Search Index'))
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Product Search Query')
        verbose_name_plural = _('Product Search Queries')

    def __str__(self):
        return f'{self.product} - {self.search_query}'


class PriceHistory(models.Model):
    product = models.ForeignKey('scrape.Product',
                                on_delete=models.CASCADE,
                                related_name='price_histories',
                                related_query_name='price_histories')
    price = models.CharField(max_length=255, verbose_name=_('Price'))
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Price History')
        verbose_name_plural = _('Price Histories')

    def __str__(self):
        return f'{self.price}'

class Match(models.Model):
    name = models.CharField(max_length=255, verbose_name=_('Name'))
    timestamp = models.DateTimeField(auto_now_add=True)

class Meta:
        verbose_name = _('Match')
        verbose_name_plural = _('Matches')

# def clean(self):
#         super().clean()
        # Any two of the products are required.
        # if not any([self.name]):
        #     raise MatchException('Product name is required.')

class MatchedProduct(models.Model):
    product_one = models.ForeignKey('scrape.Product',
                                      on_delete=models.SET_NULL,
                                      related_name='one_matched_products',
                                      related_query_name='one_matched_products',
                                      null=True, blank=True)
    product_two = models.ForeignKey('scrape.Product',
                                         on_delete=models.SET_NULL,
                                         related_name='two_matched_products',
                                         related_query_name='two_matched_products',
                                         null=True, blank=True)
    match = models.ForeignKey('scrape.Match',
                                 on_delete=models.SET_NULL,
                                         related_name='match',
                                         related_query_name='match',
                                         null=True, blank=True)
    is_vendor_match = models.BooleanField(verbose_name=_('VendorMatch'), null=True)
    is_brand_match = models.BooleanField(verbose_name=_('BrandMatch'), null=True)
    is_match = models.BooleanField(verbose_name=_('Match'), null=True)

    # def __str__(self):
    #     return f'{self.product_one}'

    class Meta:
        verbose_name = _('Matched Product')
        verbose_name_plural = _('Matched Products')

    def clean(self):
        super().clean()
        # Any two of the products are required.
        if not any([self.product_one, self.product_two]):
            raise MatchedProductException('At least two products are required.')


    __all__ = [
        'Product',
        'ProductSearchQuery',
        'PriceHistory',
        'SearchQuery',
        'Vendor',
        'VendorProduct',
        'Match',
        'MatchedProduct',
    ]
