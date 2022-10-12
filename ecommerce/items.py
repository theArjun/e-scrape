import scrapy

from itemloaders.processors import (
    MapCompose,
    TakeFirst,
)
from scrapy_djangoitem import DjangoItem
from w3lib.html import (
    remove_tags,
    replace_escape_chars,
    strip_html5_whitespace,
)

from core.utils.numbers import (
    replace_code_text,
    sanitize_price,
)
from scrape.models import Product


class ProductScraperItem(DjangoItem):
    django_model = Product

    name = scrapy.Field(input_processor=MapCompose(remove_tags,
                                                   strip_html5_whitespace),
                        output_processor=TakeFirst())
    price = scrapy.Field(input_processor=MapCompose(remove_tags,
                                                    sanitize_price),
                         output_processor=TakeFirst())
    image_link = scrapy.Field(input_processor=MapCompose(remove_tags),
                              output_processor=TakeFirst())
    rating = scrapy.Field(input_processor=MapCompose(remove_tags),
                          output_processor=TakeFirst())
    rating_count = scrapy.Field(input_processor=MapCompose(remove_tags),
                                output_processor=TakeFirst())
    link = scrapy.Field(input_processor=MapCompose(remove_tags),
                        output_processor=TakeFirst())
    meta_description = scrapy.Field(input_processor=MapCompose(remove_tags),
                                    output_processor=TakeFirst())
    meta_keywords = scrapy.Field(input_processor=MapCompose(remove_tags),
                                 output_processor=TakeFirst())
    meta_title = scrapy.Field(input_processor=MapCompose(remove_tags),
                              output_processor=TakeFirst())
    vendor = scrapy.Field(input_processor=MapCompose(remove_tags,
                                                     replace_escape_chars,
                                                     strip_html5_whitespace),
                          output_processor=TakeFirst())
    search_query = scrapy.Field(output_processor=TakeFirst())
    search_index = scrapy.Field(output_processor=TakeFirst())

    def __repr__(self):
        name = self.get('name', '')
        return f'<ProductScraperItem: {name}>'


class AmazonProductScraperItem(ProductScraperItem):
    asin = scrapy.Field(input_processor=MapCompose(remove_tags,
                                                   strip_html5_whitespace),
                        output_processor=TakeFirst())


class DarazProductScraperItem(ProductScraperItem):
    sku = scrapy.Field(input_processor=MapCompose(remove_tags,
                                                  strip_html5_whitespace),
                       output_processor=TakeFirst())
    data = scrapy.Field()
    input_processor = MapCompose(remove_tags),


class BizbazarProductScraperItem(ProductScraperItem):
    code = scrapy.Field(input_processor=MapCompose(remove_tags,
                                                   replace_escape_chars,
                                                   replace_code_text,
                                                   strip_html5_whitespace),
                        output_processor=TakeFirst())


class SastoDealProductScraperItem(ProductScraperItem):
    sku = scrapy.Field(input_processor=MapCompose(remove_tags),
                       output_processor=TakeFirst())
