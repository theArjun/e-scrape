import logging

import scrapy
from scrapy.http.response.html import HtmlResponse
from scrapy.loader import ItemLoader

from decouple import config
from fake_useragent import UserAgent
from icecream import ic
from scrapy_splash import SplashRequest

from core.utils.data import (
    ECOMMERCE_SITES,
    Site,
)
from core.utils.exceptions import QueryNotProvided
from ecommerce.items import BizbazarProductScraperItem
from ecommerce.products import get_url_param


UA = UserAgent()

logger = logging.getLogger(__name__)


class BizbazarSpider(scrapy.Spider):
    name = 'bizbazar'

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

        base_url = ECOMMERCE_SITES[Site.BIZBAZAR.value]
        url = base_url.format(get_url_param(self.query))
        logger.info('Starting request to %s', url)
        yield SplashRequest(url=url,
                            callback=self.parse,
                            headers={
                                'User-Agent': UA.random,
                            })

    def parse(self, response: HtmlResponse, **kwargs):

        referrer_url = None

        # Iterate over the paginated results.
        product_list = response.css('div#products_search_pagination_contents')
        if not product_list:
            logger.info('No products found for query %s', self.query)
            return
        for index, product in enumerate(
                product_list.css('div.ty-column4 > div.ut2-gl__item')):

            # Don't scrape more than limit specified by the user.
            if index == self.product_limit:
                break
            product_url = product.css('div.ut2-gl__image > a').attrib.get(
                'href')
            request = SplashRequest(product_url,
                                    callback=self.parse_product,
                                    meta={
                                        'index': index,
                                    },
                                    headers={
                                        'Referer': referrer_url,
                                        'User-Agent': UA.random,
                                    })
            referrer_url = product_url
            yield request

    def parse_product(self, response: HtmlResponse, **kwargs):

        loader: ItemLoader = ItemLoader(item=BizbazarProductScraperItem(),
                                        response=response)
        loader.add_css('name', 'h1.ut2-pb__title > bdi')
        loader.add_css('price', 'span.ty-price')
        loader.add_css(
            'image_link',
            'a.cm-image-previewer.cm-previewer.ty-previewer img.ty-pict.cm-image::attr(src)'
        )
        loader.add_css('rating', 'div.ty-product-review-reviews-stars')
        loader.add_css('rating_count', 'div#product_rating')
        loader.add_value('link', response.url)
        loader.add_css('meta_description',
                       'meta[name="description"]::attr(content)')
        loader.add_css('meta_keywords', 'meta[name="keywords"]::attr(content)')
        loader.add_css('meta_title', 'meta[name="title"]::attr(content)')
        loader.add_css('code', 'div.ut2-pb__sku')
        loader.add_css('vendor', 'div.ut2-vendor-block__name > a::text')
        loader.add_value('search_query', self.query)
        if search_index := response.meta.get('index'):
            loader.add_value('search_index', search_index)
        loader.add_value('search_query', self.query)
        yield loader.load_item()
