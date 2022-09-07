from tortoise import Tortoise

from .product import (
    AmazonProduct,
    BizBazarProduct,
    DarazProduct,
    Product,
    SastoDealProduct,
    SearchQuery,
)


async def init():
    # Here we create a SQLite DB using file "db.sqlite3"
    # also specify the app name of "models"
    # which contain models from "ecommerce.models"
    await Tortoise.init(db_url='sqlite://db.sqlite3',
                        modules={'models': ['ecommerce.models']})
    # Generate the schema
    await Tortoise.generate_schemas()


__all__ = [
    'init',
    'DarazProduct',
    'BizBazarProduct',
    'SastoDealProduct',
    'AmazonProduct',
    'Product',
    'SearchQuery',
]
