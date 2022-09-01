import pandas as pd
import scrapy
from fake_useragent import UserAgent

from utils.data import ECOMMERCE_SITES


# from utils.driver import get_driver
#
#
# DRIVER = get_driver()
UA = UserAgent()


class DarazSpider(scrapy.Spider):

    name = 'daraz'

    @classmethod
    def get_products(cls):
        product_data = pd.read_excel(
            'data/shrawan.xlsx',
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

        base_url = ECOMMERCE_SITES['Daraz']
        referrer_url = None

        for index, row in DarazSpider.get_products():
            product = row['Product']
            url = base_url.format(DarazSpider.get_url_param(product))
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
        # Close the driver.
        # DRIVER.quit()

    def parse(self, response, **kwargs):

        # Get the index of the product.
        index = response.meta['index']

        # box_item = selector.xpath('//div/@data-qa-locator').extract()
        box_item = response.css('div::attr(data-qa-locator)').extract_first()
        # print(box_item)
        print(box_item)
