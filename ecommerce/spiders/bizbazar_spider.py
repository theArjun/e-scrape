import scrapy
from scrapy.http.response.html import HtmlResponse
from scrapy.loader import ItemLoader

from fake_useragent import UserAgent
from icecream import ic

from core.utils.data import (
    ECOMMERCE_SITES,
    Site,
)
from ecommerce.items import BizbazarProductScraperItem
from ecommerce.products import (
    get_products,
    get_url_param,
)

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
                                      callback=self.parse_product,
                                      meta={
                                          'index': index,
                                          'search_query': search_query,
                                          'product_url': product_url
                                      },
                                      headers={
                                          'Referer': referrer_url,
                                          'User-Agent': UA.random,
                                      })
            referrer_url = product_url
            yield request

    def parse_product(self, response: HtmlResponse, **kwargs):

        product_url = response.meta['product_url']
        loader: ItemLoader = ItemLoader(item=BizbazarProductScraperItem(),
                                        response=response)
        loader.add_css('name', 'h1.ut2-pb__title > bdi')
        loader.add_css('price', 'span.ty-price')
        loader.add_css(
            'image_link',
            'a.cm-image-previewer.cm-previewer.ty-previewer img.ty-pict.cm-image::attr(src)'
        )
        loader.add_css('rating', 'div.ty-product-review-reviews-stars')
        loader.add_css('rating_count', 'div#product_rating')
        loader.add_value('link', product_url)
        loader.add_css('meta_description',
                       'meta[name="description"]::attr(content)')
        loader.add_css('meta_keywords', 'meta[name="keywords"]::attr(content)')
        loader.add_css('meta_title', 'meta[name="title"]::attr(content)')
        loader.add_css('code', 'div.ut2-pb__sku')
        loader.add_css('vendor', 'div.ut2-vendor-block__name > a::text')
        yield loader.load_item()
