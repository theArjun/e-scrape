import pandas as pd
import scrapy
from fake_useragent import UserAgent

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


class AmazonSpider(scrapy.Spider):

    name = 'amazon'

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

        base_url = ECOMMERCE_SITES[Site.AMAZON.value]
        referrer_url = None

        for index, row in AmazonSpider.get_products():
            product = row['Product']
            url = base_url.format(AmazonSpider.get_url_param(product))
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
        # Parse the product data from amazon list view
        product = response.css(
            'span.a-size-medium.a-color-base.a-text-normal::text').get()
        price = response.css('span.a-price-whole::text').get()
        rating = response.css('span.a-icon-alt::text').get()
        rating_count = response.css('span.a-size-base::text').get()
        link = response.css('a.a-link-normal.a-text-normal::attr(href)').get()
        yield {
            'product': product,
            'price': get_price(price),
            'rating': get_digits(rating),
            'rating_count': get_digits(rating_count),
            'link': link,
        }
