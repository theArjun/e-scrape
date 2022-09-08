from tortoise import fields
from tortoise.models import Model


class SearchQuery(Model):
    id = fields.IntField(pk=True)
    query = fields.CharField(255, unique=True)

    def __str__(self):
        return self.query

    class Meta:
        ordering = ['-id']

    async def save(self, *args, **kwargs) -> None:
        self.query = self.query.strip().lower()
        return await super().save(*args, **kwargs)


class Product(Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(255)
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
    sku = fields.CharField(255, null=True, unique=True)
    asin = fields.CharField(255, null=True, unique=True)
    code = fields.CharField(255, null=True, unique=True)
    search_queries = fields.ManyToManyField(
        'models.SearchQuery',
        through='product_search_query',
        null=True,
    )

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return self.name

    async def get_unique_id(self):
        if any([self.sku, self.asin, self.code]):
            return self.sku or self.asin or self.code

    @classmethod
    async def already_exists(cls,
                             asin: str = None,
                             sku: str = None,
                             code: str = None):
        if asin:
            return await Product.filter(asin=asin).exists()
        elif sku:
            return await Product.filter(sku=sku).exists()
        elif code:
            return await Product.filter(code=code).exists()
        return False

    @classmethod
    async def get_product(cls,
                          asin: str = None,
                          sku: str = None,
                          code: str = None):
        if asin:
            return await Product.filter(asin=asin).first()
        elif sku:
            return await Product.filter(sku=sku).first()
        elif code:
            return await Product.filter(code=code).first()
        return None

    async def search_query_exists(self, query):
        return await self.search_queries.filter(query=query).exists()

    async def update_price(self, price):
        self.price = price
        await self.save()


class ProductSearchQuery(Model):
    id = fields.IntField(pk=True)
    product = fields.ForeignKeyField('models.Product')
    search_query = fields.ForeignKeyField('models.SearchQuery')
    timestamp = fields.DatetimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        table = 'product_search_query'

    def __str__(self):
        return f'{self.product} - {self.search_query}'


class PriceHistory(Model):
    id = fields.IntField(pk=True)
    product = fields.ForeignKeyField('models.Product')
    price = fields.CharField(255)
    timestamp = fields.DatetimeField(auto_now_add=True)

    def __str__(self):
        return self.price
