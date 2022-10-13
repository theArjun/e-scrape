from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel


class Vendor(TimeStampedModel):
    class EcommerceSite(models.TextChoices):
        DEFAULT = 'DEFAULT', _('Default')

        DARAZ = 'DARAZ', _('Daraz')
        BIZBAZAR = 'BIZBAZAR', _('BizBazar')
        SASTODEAL = 'SASTODEAL', _('SastoDeal')
        AMAZON = 'AMAZON', _('Amazon')

    name = models.CharField(max_length=255, help_text='Name of the vendor', verbose_name='Vendor Name', )
    site = models.CharField(max_length=10, choices=EcommerceSite.choices, default=EcommerceSite.DEFAULT, help_text='Site of the vendor', verbose_name='Vendor Site', )

    class Meta:
        verbose_name = 'Vendor'
        verbose_name_plural = 'Vendors'
        ordering = ('name',)

    def __str__(self):
        return self.name


class VendorProduct(TimeStampedModel):
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name='vendor_products')
    product = models.ForeignKey('scrape.Product', on_delete=models.CASCADE, related_name='vendor_products')

    class Meta:
        verbose_name = 'Vendor Product'
        verbose_name_plural = 'Vendor Products'
        ordering = ('vendor', 'product')
        unique_together = ('vendor', 'product')

    def __str__(self):
        return f'{self.vendor.name} - {self.product.name}'
