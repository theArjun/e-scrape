from typing import (
    Any,
    Coroutine,
)

from tortoise import fields
from tortoise.models import Model


class SearchQuery(Model):
    id = fields.IntField(pk=True)
    query = fields.CharField(255, unique=True)
    timestamp = fields.DatetimeField(auto_now_add=True)

    def __str__(self):
        return self.query

    class Meta:
        ordering = ["-timestamp"]

    async def save(self, *args, **kwargs) -> None:
        self.query = self.query.strip().lower()
        return await super().save(*args, **kwargs)


class Product(Model):

    id = fields.IntField(pk=True)
    name = fields.CharField(255, unique=True)
    price = fields.CharField(255)
    image = fields.CharField(255)
    description = fields.CharField(255)
    vendor = fields.CharField(255)
    link = fields.CharField(255)
    rating = fields.CharField(255)
    rating_count = fields.CharField(255)
    review_count = fields.IntField()
    search_count = fields.IntField()
    timestamp = fields.DatetimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["-timestamp"]
        abstract = True


class DarazProduct(Product):
    pass


class BizBazarProduct(Product):
    pass


class SastoDealProduct(Product):
    pass


class AmazonProduct(Product):
    pass


class PriceHistory(Model):

    id = fields.IntField(pk=True)
    product = fields.ForeignKeyField('models.Product', related_name='prices')
    price = fields.CharField(255)
    timestamp = fields.DatetimeField(auto_now_add=True)

    def __str__(self):
        return self.price
