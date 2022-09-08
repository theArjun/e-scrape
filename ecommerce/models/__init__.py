from tortoise import Tortoise

from .product import (
    Product,
    ProductSearchQuery,
    SearchQuery,
)


async def init():
    # Here we create a SQLite DB using file "db.sqlite3"
    # also specify the app name of "models"
    # which contain models from "ecommerce.models"
    # await Tortoise.init(db_url='sqlite://db.sqlite3',
    #                     modules={'models': ['ecommerce.models']})
    # Connect to postgres
    await Tortoise.init(
        db_url='postgres://postgres:github.com@localhost:5432/ecommerce',
        modules={'models': ['ecommerce.models']})
    # Generate the schema
    await Tortoise.generate_schemas()


__all__ = [
    'init',
    'Product',
    'SearchQuery',
    'ProductSearchQuery',
]
