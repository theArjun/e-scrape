import scrapy

import pandas as pd
from fake_useragent import UserAgent

from core.utils.data import (
    ECOMMERCE_SITES,
    Site,
)
from core.utils.numbers import sanitize_price


UA = UserAgent()


class SastodealSpider(scrapy.Spider):

    name = 'sastodeal'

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

        base_url = ECOMMERCE_SITES[Site.SASTODEAL.value]
        referrer_url = None

        for index, row in SastodealSpider.get_products():
            product = row['Product']
            url = base_url.format(SastodealSpider.get_url_param(product))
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

    def parse(self, response, **kwargs):
        message_notice: str = response.css('div.message::text').get()
        prompt_message = 'Your search returned no results.'
        if prompt_message in message_notice:
            return None

        product_list = response.css('ol.products')
        for product in product_list.css(
                'li.item > div.product-item-info > div.product-item-details'):
            product_name = product.css(
                'strong > a.product-item-link::text').get().strip()
            product_price = sanitize_price(
                product.css('span.price::text').get().strip())
            product_url = product.css(
                'strong > a.product-item-link').attrib['href']
            yield {
                'product_name': product_name,
                'product_price': product_price,
                'product_url': product_url,
            }
