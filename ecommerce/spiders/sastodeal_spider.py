import scrapy
from scrapy.http import HtmlResponse
from scrapy.loader import ItemLoader

from fake_useragent import UserAgent
from icecream import ic

from core.utils.exceptions import QueryNotProvided
from core.utils.data import (
    ECOMMERCE_SITES,
    Site,
)
from ecommerce.items import SastoDealProductScraperItem
from ecommerce.products import get_url_param
from decouple import config

UA = UserAgent()


class SastodealSpider(scrapy.Spider):
    name = 'sastodeal'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.query = query if (query := kwargs.get('query')) else None
        if not self.query:
            raise QueryNotProvided('Please enter a search term')
        default_product_limit = config('PRODUCT_LIMIT', cast=int)
        self.product_limit = limit if (
            limit := kwargs.get('limit')) else default_product_limit

    def start_requests(self):

        base_url = ECOMMERCE_SITES[Site.SASTODEAL.value]
        name = self.query
        url = base_url.format(get_url_param(name))
        yield scrapy.Request(url=url,
                             callback=self.parse,
                             meta={'search_query': name},
                             headers={
                                 'User-Agent': UA.random,
                             })

    def parse(self, response: HtmlResponse, **kwargs):

        search_query = response.meta['search_query']
        referrer_url = None

        # Check if the page is paginated list or the product page.
        attribute = 'itemscope'
        value = 'itemscope'
        # Check if the xpath is present.
        if response.xpath(f'//body[@{attribute}="{value}"]'):
            self.parse_product(response)

        message_notice: str = response.css('div.message::text').get()
        prompt_message = 'Your search returned no results.'
        if prompt_message in message_notice:
            ic('No results found.')
            products_count = 0
            return
        product_list = response.css('ol.products')
        product_css = 'li.item > div.product-item-info'
        for index, product in enumerate(product_list.css(product_css)):

            # Don't scrape more than limit specified by the user.
            if index == self.product_limit:
                break

            product_url = product.css(
                'strong > a.product-item-link').attrib['href']
            product_image_link = product.css('img::attr(src)').get()
            request = scrapy.Request(
                url=product_url,
                callback=self.parse_product,
                meta={
                    'search_query': search_query,
                    'product_image_link': product_image_link,
                },
                headers={
                    'User-Agent': UA.random,
                    'referrer_url': referrer_url,
                })
            referrer_url = product_url
            yield request

    @staticmethod
    def parse_product(response: HtmlResponse, **kwargs):

        search_query = response.meta['search_query']
        product_image_link = response.meta.get('product_image_link')

        # Check if the page is paginated list or the product page.
        attribute = 'itemscope'
        value = 'itemscope'
        # Check if the xpath is present.
        if not response.xpath(f'//body[@{attribute}="{value}"]'):
            return

        loader = ItemLoader(item=SastoDealProductScraperItem(),
                            response=response)

        loader.add_value('link', response.url)
        loader.add_xpath('name', '//h1[@class="page-title"]/span/text()')
        loader.add_css('price', 'span.price::text')
        loader.add_css(
            'sku', '#product-attribute-specs-table > span:nth-child(3)::text')
        loader.add_value('image_link', product_image_link)
        loader.add_css('meta_title', 'title::text')
        loader.add_css('meta_description',
                       'meta[name="description"]::attr(content)')
        loader.add_css('meta_keywords', 'meta[name="keywords"]::attr(content)')
        loader.add_css('vendor', '#profileconnect::text')
        loader.add_css('rating', '#product-overall-rating-summary::text')
        loader.add_xpath('rating_count',
                         '//span[@itemprop="reviewCount"]/text()')
        yield loader.load_item()
