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
    bizbazar_ratings = fields.FloatField(default=0.0)
    bizbazar_reviews = fields.IntField(default=0)
    bizbazar_search_count = fields.IntField(default=0)

    daraz_name = fields.CharField(max_length=255)
    daraz_link = fields.CharField(max_length=255)
    daraz_price = fields.DecimalField(max_digits=10,
                                      decimal_places=2,
                                      default=0.0)
    daraz_vendor = fields.CharField(max_length=255)
    daraz_accessed_at = fields.DatetimeField(null=True)
    daraz_ratings = fields.FloatField(default=0.0)
    daraz_reviews = fields.IntField(default=0)
    daraz_search_count = fields.IntField(default=0)

    sastodeal_name = fields.CharField(max_length=255)
    sastodeal_link = fields.CharField(max_length=255)
    sastodeal_price = fields.DecimalField(max_digits=10,
                                          decimal_places=2,
                                          default=0.0)
    sastodeal_vendor = fields.CharField(max_length=255)
    sastodeal_accessed_at = fields.DatetimeField(null=True)
    sastodeal_ratings = fields.FloatField(default=0.0)
    sastodeal_reviews = fields.IntField(default=0)
    sastodeal_search_count = fields.IntField(default=0)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.name
