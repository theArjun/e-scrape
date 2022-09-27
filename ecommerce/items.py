import scrapy

from itemloaders.processors import (
    MapCompose,
    TakeFirst,
)
from scrapy_djangoitem import DjangoItem
from w3lib.html import (
    remove_tags,
    strip_html5_whitespace,
)

from core.utils.numbers import sanitize_price
from scrape.models import Product


class ProductScraperItem(DjangoItem):
    django_model = Product

    name = scrapy.Field(input_processor=MapCompose(remove_tags,
                                                   strip_html5_whitespace),
                        output_processor=TakeFirst())
    price = scrapy.Field(input_processor=MapCompose(remove_tags,
                                                    sanitize_price),
                         output_processor=TakeFirst())
    rating = scrapy.Field(input_processor=MapCompose(remove_tags),
                          output_processor=TakeFirst())
    rating_count = scrapy.Field(input_processor=MapCompose(remove_tags),
                                output_processor=TakeFirst())
    link = scrapy.Field(output_processor=TakeFirst())
    meta_description = scrapy.Field(input_processor=MapCompose(remove_tags),
                                    output_processor=TakeFirst())
    meta_keywords = scrapy.Field(output_processor=TakeFirst())
    meta_title = scrapy.Field(output_processor=TakeFirst())
    main_image = scrapy.Field(output_processor=TakeFirst())
    vendor = scrapy.Field(output_processor=TakeFirst())


class AmazonProductScraperItem(ProductScraperItem):
    asin = scrapy.Field(output_processor=TakeFirst())


class DarazProductScraperItem(ProductScraperItem):
    sku = scrapy.Field(output_processor=TakeFirst())


class BizbazarProductScraperItem(ProductScraperItem):
    code = scrapy.Field(output_processor=TakeFirst())


class SastoDealProductScraperItem(ProductScraperItem):
    sku = scrapy.Field(output_processor=TakeFirst())
