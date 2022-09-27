import scrapy
from fake_useragent import UserAgent
from scrapy.http.response.html import HtmlResponse

from ecommerce.items import ProductScraperItem
from ecommerce.products import (
    get_products,
    get_url_param,
)
from utils.data import (
    ECOMMERCE_SITES,
    Site,
)


UA = UserAgent()


class DarazSpider(scrapy.Spider):

    name = 'daraz'

    def start_requests(self):

        base_url = ECOMMERCE_SITES[Site.DARAZ.value]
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

    def parse(self, response, **kwargs):

        # box_item = selector.xpath('//div/@data-qa-locator').extract()
        # box_item = response.css('div::attr(data-qa-locator)').extract_first()
        # print(box_item)
        index = response.meta['index']
        search_query = response.meta['search_query']
        if index == 1:
            return

        referrer_url = None

        # Iterate over the paginated results.
