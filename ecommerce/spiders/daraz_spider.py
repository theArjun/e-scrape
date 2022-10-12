import json
import warnings
import logging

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
from ecommerce.items import DarazProductScraperItem
from ecommerce.products import get_url_param

UA = UserAgent()
logger = logging.getLogger(__name__)


class DarazSpider(scrapy.Spider):
    name = 'daraz'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.query = query if (query := kwargs.get('query')) else None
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
        yield SplashRequest(url=url,
                            callback=self.parse,
                            headers={
                                'User-Agent': UA.random,
                            })

    def parse(self, response: HtmlResponse, **kwargs):

        referrer_url = None

        # Iterate over the paginated results.
        attribute = 'data-qa-locator'
        value = 'general-products'
        products = response.xpath(f'//div[@{attribute}="{value}"]')
        product_urls = products.css('a::attr(href)').extract()
        logger.info('Found %s products', len(product_urls))
        for index, url in enumerate(product_urls):
            url = f'https:{url}' if not url.startswith(
                'https') and '//www' in url else url
            # Dont scrape more than 2 pages.
            if index == self.product_limit:
                break
            request = SplashRequest(url=to_unicode(url),
                                    callback=self.parse_product,
                                    meta={
                                        'index': index,
                                    },
                                    headers={
                                        'Referer': referrer_url,
                                        'User-Agent': UA.random,
                                    })
            # The url is used for referrer.
            referrer_url = url
            yield request

    def parse_product(self, response: HtmlResponse, **kwargs):

        loader: ItemLoader = ItemLoader(item=DarazProductScraperItem(),
                                        response=response)

        # Get all the script tags.
        scripts = response.xpath('//script').extract()
        logger.info('Found %s scripts tags in Daraz', len(scripts))
        # Get the script tag that contains the product data.
        script = next((script for script in scripts if 'app.run' in script),
                      None)
        logger.info('Found script tag with product data in Daraz')
        # Get the line number inside script.
        line = next((line for line in script.splitlines() if 'app.run' in line),
                    None)
        logger.info('Found line with product data in Daraz')
        # Remove the 'app.run(' and ');' from the line.
        line = line.replace('app.run(', '').replace(
            '}}});',
            '}}}',
        )
        logger.info('Removed app.run and ); from line in Daraz')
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
