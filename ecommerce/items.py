import scrapy

from itemloaders.processors import (
    MapCompose,
    TakeFirst,
)
from w3lib.html import (
    remove_tags,
    strip_html5_whitespace,
)

from core.utils.numbers import sanitize_price


class ProductScraperItem(scrapy.Item):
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
    link = scrapy.Field()
    meta_description = scrapy.Field(input_processor=MapCompose(remove_tags),
                                    output_processor=TakeFirst())
    meta_keywords = scrapy.Field()
    meta_title = scrapy.Field()
    main_image = scrapy.Field()
    asin = scrapy.Field()
    sku = scrapy.Field()
    code = scrapy.Field()
    vendor = scrapy.Field()
