import json
import logging
import warnings

import scrapy
from scrapy.http import HtmlResponse
from scrapy.loader import ItemLoader
from scrapy.utils.python import to_unicode

from decouple import config
from fake_useragent import UserAgent
from scrapy_splash import SplashRequest
from core.utils.data import (
    ECOMMERCE_SITES,
    Site,
)
from core.utils.exceptions import QueryNotProvided
from core.utils.urls import get_url_param
from ecommerce.items import DarazProductScraperItem

UA = UserAgent()
logger = logging.getLogger(__name__)


class DarazSpider(scrapy.Spider):
    name = 'daraz'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.query = query if (query := kwargs.get('query')) else None
        self.plus = plus if (plus := kwargs.get('plus')) else False
        if not self.query:
            logger.error('Search query not provided in Bizbazar Spider')
            raise QueryNotProvided('Please enter a search term')
        default_product_limit = config('PRODUCT_LIMIT', cast=int)
        self.product_limit = limit if (
            limit := kwargs.get('limit')) else default_product_limit
        if not limit:
            logger.info(
                'Product limit not provided in Bizbazar Spider, defaulting to %s',
                default_product_limit)

    def start_requests(self):
        base_url = ECOMMERCE_SITES[Site.DARAZ.value]
        url = to_unicode(base_url.format(get_url_param(self.query)))
        logger.info('Starting request to %s', url)
        yield scrapy.Request(url=url,
                             callback=self.parse,
                             headers={
                                 'User-Agent': UA.random,
                             })

    def parse(self, response: HtmlResponse, **kwargs):

        referrer_url = None

        # Get all the script tags.
        scripts = response.xpath('//script').extract()
        # Get the script tag that contains the product data.
        script = next(
            (script for script in scripts if 'window.pageData' in script), None)
        # Get the line number inside script.
        line = next(
            (line for line in script.splitlines() if 'window.pageData' in line),
            None)
        # Remove the 'app.run(' and ');' from the line.
        line = line.replace('<script>window.pageData=', '').replace(
            '</script>',
            '',
        )
        # Convert the line to a dictionary.
        data = json.loads(line)

        try:
            products = data.get('mods').get('listItems')
            for index, product in enumerate(products):
                product_url = product.get('productUrl')
                if 'https' not in product_url and '//www' in product_url:
                    product_url = product_url.replace('//www', 'https://www')
                if self.plus:
                    yield scrapy.Request(
                        url=product_url,
                        callback=self.parse_product,
                        meta={
                            'index': index,
                        },
                    )
                else:
                    loader: ItemLoader = ItemLoader(
                        item=DarazProductScraperItem(), response=response)

                    name = product.get('name')
                    price = product.get('price')
                    image_link = product.get('image')
                    rating = product.get('ratingScore')
                    rating_count = product.get('review')
                    sku = product.get('cheapest_sku')
                    vendor = product.get('sellerName')

                    loader.add_value('name', name)
                    loader.add_value('price', str(price))
                    loader.add_value('image_link', image_link)
                    loader.add_value('rating', str(rating))
                    loader.add_value('rating_count', str(rating_count))
                    loader.add_value('link', product_url)
                    loader.add_value('sku', sku)
                    loader.add_value('vendor', vendor)
                    loader.add_value('data', product)

                    loader.add_value('search_index', index)
                    loader.add_value('search_query', self.query)
                    yield loader.load_item()

        except AttributeError:
            logger.error('No products found in %s', response.url)

    def parse_product(self, response: HtmlResponse, **kwargs):

        loader: ItemLoader = ItemLoader(item=DarazProductScraperItem(),
                                        response=response)

        # Get all the script tags.
        scripts = response.xpath('//script').extract()
        # Get the script tag that contains the product data.
        script = next((script for script in scripts if 'app.run' in script),
                      None)
        # Get the line number inside script.
        line = next((line for line in script.splitlines() if 'app.run' in line),
                    None)
        # Remove the 'app.run(' and ');' from the line.
        line = line.replace('app.run(', '').replace(
            '}}});',
            '}}}',
        )
        # Convert the line to a dictionary.
        data = json.loads(line)

        try:
            fields = data.get('data').get('root').get('fields')
            product = fields.get('product')
            rating_data = product.get('rating')
            sku_infos = fields.get('skuInfos').get('0')
            data_layer = sku_infos.get('dataLayer')
            price = sku_infos.get('price')
            product_option = fields.get('productOption')
            sku_base = product_option.get('skuBase')
            skus = sku_base.get('skus')
            product_sku = skus[0].get('innerSkuId')

            name = data_layer.get('pdt_name')
            if 'salePrice' in price:
                price = price.get('salePrice').get('value')
            else:
                price = price.get('originalPrice').get('value')
            image_link = data_layer.get('pdt_photo')
            rating = rating_data.get('score')
            rating_count = rating_data.get('total')
            vendor = data_layer.get('seller_name')

            loader.add_value('name', name)
            loader.add_value('price', str(price))
            loader.add_value('image_link', image_link)
            loader.add_value('rating', str(rating))
            loader.add_value('rating_count', str(rating_count))
            loader.add_value('link', response.url)
            loader.add_css('meta_description',
                           'meta[name="description"]::attr(content)')
            loader.add_css('meta_keywords',
                           'meta[name="keywords"]::attr(content)')
            loader.add_css('meta_title', 'meta[name="title"]::attr(content)')
            loader.add_value('sku', product_sku)
            loader.add_value('vendor', vendor)
            loader.add_value('data', data)

            loader.add_value('search_index', response.meta.get('index'))
            loader.add_value('search_query', self.query)
            yield loader.load_item()
        except AttributeError:
            warnings.warn(f'No data found for {response.url}')
