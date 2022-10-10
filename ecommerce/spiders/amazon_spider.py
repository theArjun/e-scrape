import scrapy
from scrapy.http.response.html import HtmlResponse
from scrapy.loader import ItemLoader

from decouple import config
from fake_useragent import UserAgent

from core.utils.data import (
    ECOMMERCE_SITES,
    Site,
)
from ecommerce.items import AmazonProductScraperItem
from ecommerce.products import get_url_param


UA = UserAgent()


class AmazonSpider(scrapy.Spider):
    name = 'amazon'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.query = query if (query := kwargs.get('query')) else None
        default_product_limit = config('PRODUCT_LIMIT', cast=int)
        self.product_limit = limit if (
            limit := kwargs.get('limit')) else default_product_limit

    def start_requests(self):

        base_url = ECOMMERCE_SITES[Site.AMAZON.value]

        name = self.query
        url = base_url.format(get_url_param(name))
        yield scrapy.Request(url=url,
                             callback=self.parse,
                             meta={'search_query': name},
                             headers={
                                 'User-Agent': UA.random,
                             })

    def parse(self, response: HtmlResponse, **kwargs):

        # Get the paginated results.
        # For now, don't crawl more than 4 products.
        search_query = response.meta['search_query']
        referrer_url = None

        # Iterate over the paginated results.
        for index, product in enumerate(response.css('div.s-result-item')):

            # Don't scrape more than limit specified by the user.
            if index == self.product_limit:
                break

            if link := product.css('a.a-link-normal.a-text-normal::attr(href)'):
                request = response.follow(link.get(),
                                          callback=self.parse_product,
                                          meta={
                                              'index': index,
                                              'search_query': search_query
                                          },
                                          headers={
                                              'Referer': referrer_url,
                                              'User-Agent': UA.random,
                                          })
                referrer_url = link.get()
                yield request

    def parse_product(self, response: HtmlResponse, **kwargs) -> None:
        """
        We're using the ItemLoader class to load the AmazonProductScraperItem class,
        and then we're adding the data we want to scrape to the loader

        """
        search_query = response.meta['search_query']
        loader: ItemLoader = ItemLoader(item=AmazonProductScraperItem(),
                                        response=response)
        loader.add_css('name', 'span#productTitle::text')
        loader.add_css('price', 'span.a-price-whole::text')
        loader.add_css('rating', 'span#acrPopover::attr(title)')
        loader.add_css('rating_count', 'span#acrCustomerReviewText::text')
        loader.add_value('link', response.url)
        loader.add_css('meta_description',
                       'meta[name="description"]::attr(content)')
        loader.add_css('meta_keywords', 'meta[name="keywords"]::attr(content)')
        loader.add_css('meta_title', 'meta[name="title"]::attr(content)')
        loader.add_css('image_link', 'div#imgTagWrapperId img::attr(src)')
        loader.add_css('asin', 'input#ASIN::attr(value)')
        loader.add_css('vendor', 'a#bylineInfo::text')
        yield loader.load_item()
