from tortoise import run_async

from ecommerce.models import (
    Product,
    init,
)


async def run():
    await init()
    _product = await Product.create(name='test',
                                    bizbazar_name='test',
                                    bizbazar_link='test',
                                    bizbazar_price=0.0,
                                    bizbazar_vendor='test',
                                    daraz_name='test',
                                    daraz_link='test',
                                    daraz_price=0.0,
                                    daraz_vendor='test')
    print(_product.name)


# run_async is a helper function to run simple async Tortoise scripts.
run_async(run())
