import scrapy
from fake_useragent import UserAgent
from scrapy.http.response.html import HtmlResponse
from scrapy.loader import ItemLoader

from ecommerce.items import ProductScraperItem
from ecommerce.models import (
    Product,
    SearchQuery,
    init,
)
from ecommerce.products import (
    get_products,
    get_url_param,
)
from utils.data import (
    ECOMMERCE_SITES,
    Site,
)

UA = UserAgent()


async def save_to_db(item: ProductScraperItem, search_query: str):
    """
    Save the scraped data to the database.
    """
    await init()
    query = search_query.strip().lower()
    _search_query, created = await SearchQuery.get_or_create(query=query)
    asin = item.get('asin')
    if await Product.already_exists(asin=asin):
        _product = await Product.get_product(asin=asin)

        # Update search query
        if not _product.search_query_exists(query=query):
            _product.search_queries.add(_search_query)
            await _product.save()

        # Check if price has changed
        current_price = item.get('price')
        if _product.price != current_price:
            await _product.update_price(current_price)
        return
    else:
        _product = await Product.create(name=item['name'],
                                        price=item['price'],
                                        image=item['main_image'],
                                        description=item['meta_description'],
                                        vendor=item['meta_keywords'],
                                        link=item['link'],
                                        rating=item['rating'],
                                        rating_count=item['rating_count'])
    _product.search_queries.add(_search_query)
    await _product.save()
    print(_product.name)


class AmazonSpider(scrapy.Spider):
    name = 'amazon'

    def start_requests(self):
        base_url = ECOMMERCE_SITES[Site.AMAZON.value]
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
            referrer_url = url
            yield request

    def parse(self, response: HtmlResponse, **kwargs):

        # Get the paginated results.
        # For now, don't crawl more than 4 products.
        index = response.meta['index']
        search_query = response.meta['search_query']
        if index == 1:
            return

        referrer_url = None

        # Iterate over the paginated results.
        for product in response.css('div.s-result-item'):
            if link := product.css('a.a-link-normal.a-text-normal::attr(href)'):
                request = response.follow(link.get(),
                                          callback=self.parse_items,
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

    async def parse_items(self, response: HtmlResponse, **kwargs) -> None:
        """
        We're using the ItemLoader class to load the ProductScraperItem class,
        and then we're adding the data we want to scrape to the loader

        :param response: The response object that was returned from the request
        """
        search_query = response.meta['search_query']
        loader: ItemLoader = ItemLoader(item=ProductScraperItem(),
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
        loader.add_css('main_image', 'div#imgTagWrapperId img::attr(src)')
        loader.add_css('asin', 'input#ASIN::attr(value)')
        loader.add_css('vendor', 'a#bylineInfo::text')
        item = loader.load_item()
        # await save_to_db(item, search_query)
        yield item
