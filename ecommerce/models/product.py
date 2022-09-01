from tortoise import fields
from tortoise.models import Model


class Product(Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=255)

    bizbazar_name = fields.CharField(max_length=255)
    bizbazar_link = fields.CharField(max_length=255)
    bizbazar_price = fields.DecimalField(max_digits=10,
                                         decimal_places=2,
                                         default=0.0)
    bizbazar_vendor = fields.CharField(max_length=255)
    bizbazar_accessed_at = fields.DatetimeField(null=True)

    daraz_name = fields.CharField(max_length=255)
    daraz_link = fields.CharField(max_length=255)
    daraz_price = fields.DecimalField(max_digits=10,
                                      decimal_places=2,
                                      default=0.0)
    daraz_vendor = fields.CharField(max_length=255)
    daraz_accessed_at = fields.DatetimeField(null=True)

    class Meta:
        ordering = ['id']
