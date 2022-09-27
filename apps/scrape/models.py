from django.db import models
from django.utils.translation import gettext_lazy as _

from model_utils.models import TimeStampedModel

from .exceptions import ProductException
from .managers import ProductManager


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

    # General Fields
    name = models.CharField(max_length=255, verbose_name=_('Name'))
    price = models.CharField(max_length=255, verbose_name=_('Price'))
    link = models.CharField(max_length=500, verbose_name=_('Link'))
    image_link = models.CharField(_('Image Link'), null=True, blank=True, max_length=500)
    vendor = models.CharField(max_length=255, verbose_name=_('Vendor'))
    description = models.TextField(verbose_name=_('Description'), null=True, blank=True)
    ecommerce_site = models.CharField(max_length=10,
                                      choices=EcommerceSite.choices,
                                      default=EcommerceSite.DEFAULT,
                                      verbose_name=_('Ecommerce Site'))

    # Meta Fields
    sku = models.CharField(max_length=255, verbose_name=_('SKU'), unique=True, null=True, blank=True)
    asin = models.CharField(max_length=255, verbose_name=_('ASIN'), unique=True, null=True, blank=True)
    code = models.CharField(max_length=255, verbose_name=_('Code'), unique=True, null=True, blank=True)
    total_results = models.IntegerField(verbose_name=_('Total Results'))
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
    search_queries = models.ManyToManyField(
        SearchQuery,
        through='ProductSearchQuery',
        verbose_name=_('Search Queries'),
    )

    objects = ProductManager()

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
        elif self.ecommerce_site == self.EcommerceSite.SASTOBAZAR:
            self.sku = unique_id
            self.save()
        else:
            raise ProductException('Unknown Ecommerce Site.')

    @classmethod
    def daraz_products(cls):
        return cls.objects.filter(ecommerce_site=cls.EcommerceSite.DARAZ)

    @classmethod
    def bizbazar_products(cls):
        return cls.objects.filter(ecommerce_site=cls.EcommerceSite.BIZBAZAR)

    @classmethod
    def sastobazar_products(cls):
        return cls.objects.filter(ecommerce_site=cls.EcommerceSite.SASTOBAZAR)

    @classmethod
    def amazon_products(cls):
        return cls.objects.filter(ecommerce_site=cls.EcommerceSite.AMAZON)

    @classmethod
    def get_products(cls, ecommerce_site):
        if ecommerce_site == cls.EcommerceSite.DARAZ:
            return cls.daraz_products()
        elif ecommerce_site == cls.EcommerceSite.BIZBAZAR:
            return cls.bizbazar_products()
        elif ecommerce_site == cls.EcommerceSite.SASTOBAZAR:
            return cls.sastobazar_products()
        elif ecommerce_site == cls.EcommerceSite.AMAZON:
            return cls.amazon_products()
        else:
            raise ProductException('Unknown Ecommerce Site.')


class ProductSearchQuery(models.Model):
    product = models.ForeignKey('scrape.Product', on_delete=models.CASCADE)
    search_query = models.ForeignKey('scrape.SearchQuery',
                                     on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Product Search Query')
        verbose_name_plural = _('Product Search Queries')

    def __str__(self):
        return f'{self.product} - {self.search_query}'


class PriceHistory(models.Model):
    product = models.ForeignKey('scrape.Product', on_delete=models.CASCADE)
    price = models.CharField(max_length=255, verbose_name=_('Price'))
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Price History')
        verbose_name_plural = _('Price Histories')

    def __str__(self):
        return f'{self.product} - {self.price} - {self.timestamp}'
