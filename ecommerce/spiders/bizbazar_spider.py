import pandas as pd
import scrapy
from fake_useragent import UserAgent
from icecream import ic

from utils.data import (
    ECOMMERCE_SITES,
    Site,
)
from utils.numbers import get_price


UA = UserAgent()


# Function to extract the list of digits from string
def get_digits(string):
    _str = ''.join([i for i in string if i.isdigit()])
    try:
        return int(_str)
    except ValueError:
        return 0


class BizbazarSpider(scrapy.Spider):
    name = 'bizbazar'

    @classmethod
    def get_products(cls):
        product_data = pd.read_excel(
            'data/products.xlsx',
            sheet_name='Default',
        )
        for index, row in product_data.iterrows():

            # For now, don't crawl more than 4 products.
            if index == 1:
                break

            is_done = row['Done']
            if is_done == 1:
                continue
            yield index, row

    @classmethod
    def get_url_param(cls, name):
        return name.replace(' ', '+')

    def start_requests(self):

        base_url = ECOMMERCE_SITES[Site.BIZBAZAR.value]
        referrer_url = None

        for index, row in BizbazarSpider.get_products():
            product = row['Product']
            url = base_url.format(BizbazarSpider.get_url_param(product))
            request = scrapy.Request(url=url,
                                     callback=self.parse,
                                     meta={'index': index},
                                     headers={
                                         'Referer': referrer_url,
                                         'User-Agent': UA.random,
                                     })
            # The url is used for referrer.
            referrer_url = url
            yield request

    def parse_items(self, response, **kwargs):
        products_found_str: str = response.css(
            'span.ty-mainbox-title__right::text').get()
        products_found = get_digits(products_found_str)

        if products_found == 0:
            return

        product_list = response.css('div#products_search_pagination_contents')
        for product in product_list.css('div.ty-column4 > div.ut2-gl__item'):
            name_el = product.css('div.ut2-gl__name')
            product_name = name_el.css('a::text').get().strip()
            product_url = name_el.css('a').attrib['href']
            price_el = product.css('div.ut2-gl__price')
            product_price = price_el.css('bdi:nth-child(1)::text').get()
            # yield {
            #     'product_name': product_name,
            #     'product_price': product_price,
            #     'product_url': product_url,
            # }

            yield scrapy.Request(url=product_url,
                                 callback=self.parse_product,
                                 headers={
                                     'Referer': response.url,
                                     'User-Agent': UA.random,
                                 })

    def parse_product(self, response, **kwargs):
        """
        It takes the response object, extracts the product name, price, and url, and\
        then yields a dictionary with those values

        :param response: The response object that was returned from the start_urls request
        """
        product_name = response.css('h1.ut2-pb__title::text').get()
        product_price = response.css('span.ty-price::text').get()
        product_url = response.url
        yield {
            'product_name': product_name,
            'product_price': product_price,
            'product_url': product_url,
        }
