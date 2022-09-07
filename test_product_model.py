from tortoise import run_async

from ecommerce.models import (
    DarazProduct,
    SearchQuery,
    init,
)


async def run():
    await init()
    _search_query: SearchQuery = await SearchQuery.create(query="test")
    _product = await DarazProduct.create(name='test',
                                         price='test',
                                         image='test',
                                         description='test',
                                         vendor='test',
                                         link='test',
                                         rating='test',
                                         rating_count='test',
                                         review_count=1,
                                         search_count=1)
    print(_product.name)


# run_async is a helper function to run simple async Tortoise scripts.
run_async(run())
