from tortoise import run_async

from ecommerce.models import (
    Product,
    SearchQuery,
    init,
)


async def run():
    await init()
    _search_query, created = await SearchQuery.get_or_create(query="test")
    _product = await Product.create(name='test',
                                    price='test',
                                    image='test',
                                    description='test',
                                    vendor='test',
                                    link='test',
                                    rating='test',
                                    rating_count='test',
                                    review_count=1,
                                    search_count=1)
    _product.search_queries.add(_search_query)
    await _product.save()
    print(_product.name)


# run_async is a helper function to run simple async Tortoise scripts.
run_async(run())
