import pandas as pd
import scrapy

from utils.data import ECOMMERCE_SITES
from utils.driver import get_driver


DRIVER = get_driver()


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
            if index == 4:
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
                                     })
            # The url is used for referrer.
            referrer_url = url
            yield request
        # Close the driver.
        DRIVER.quit()

    def parse(self, response, **kwargs):

        # grid_item_class = 'gridItem--'
        # grid_item_class_xpath = f'//div[starts-with(@class, "{grid_item_class}")]'

        DRIVER.get(response.url)


# Combining with selenium
# https://medium.com/swlh/web-scraping-with-selenium-scrapy-9d9c2e9d83b1
