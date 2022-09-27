import scrapy
from fake_useragent import UserAgent
from icecream import ic
from scrapy.http.response.html import HtmlResponse
from scrapy.loader import ItemLoader

from ecommerce.items import ProductScraperItem
from ecommerce.products import (
    get_products,
    get_url_param,
)
from utils.data import (
    ECOMMERCE_SITES,
    Site,
)
from utils.numbers import get_digits


UA = UserAgent()


class BizbazarSpider(scrapy.Spider):
    name = 'bizbazar'

    def start_requests(self):

        base_url = ECOMMERCE_SITES[Site.BIZBAZAR.value]
        referrer_url = None

        for index, row in get_products():
            name = row['Product']
            url = base_url.format(get_url_param(name))
            request = scrapy.Request(url=url,
                                     callback=self.parse,
                                     meta={
                                         'index': index,
                                         'search_query': name
                                     },
                                     headers={
                                         'Referer': referrer_url,
                                         'User-Agent': UA.random,
                                     })
            # The url is used for referrer.
            referrer_url = url
            yield request

    def parse(self, response: HtmlResponse, **kwargs):

        index = response.meta['index']
        search_query = response.meta['search_query']
        if index == 1:
            return

        referrer_url = None

        # Iterate over the paginated results.
        product_list = response.css('div#products_search_pagination_contents')
        for product in product_list.css('div.ty-column4 > div.ut2-gl__item'):
            name_el = product.css('div.ut2-gl__name')
            product_url = name_el.css('a').attrib['href']
            request = response.follow(product_url,
                                      callback=self.parse_items,
                                      meta={
                                          'index': index,
                                          'search_query': search_query
                                      },
                                      headers={
                                          'Referer': referrer_url,
                                          'User-Agent': UA.random,
                                      })
            referrer_url = product_url
            yield request

    def parse_items(self, response: HtmlResponse, **kwargs):

        search_query = response.meta['search_query']
        ic(search_query, response.text)
        loader: ItemLoader = ItemLoader(item=ProductScraperItem(),
                                        response=response)
        # ic(loader.load_item())
        # loader.add_css('name', 'h1.ut2-pb__title::text')
        # loader.add_css('price', 'span.ty-price::text')
        # loader.add_css('rating', 'div.ty-product-review-reviews-stars::text')
        # loader.add_css('rating_count', 'div#product_rating::text')
        # loader.add_css('link', response.url)
        # loader.add_css('meta_description', 'div.product_image img::attr(src)')
        # loader.add_css('meta_keywords', 'div.product_image img::attr(src)')
        # loader.add_css('meta_title', 'div.product_image img::attr(src)')
        # loader.add_css('main_image', 'div.product_image img::attr(src)')
        loader.add_value('vendor', 'Bizbazar')
        # loader.add_value('code', get_digits(response.url))
        yield loader.load_item()
