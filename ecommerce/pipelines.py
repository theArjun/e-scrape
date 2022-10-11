from icecream import ic
from itemadapter import ItemAdapter

from ecommerce.items import (
    AmazonProductScraperItem,
    BizbazarProductScraperItem,
    DarazProductScraperItem,
    SastoDealProductScraperItem,
)
from scrape.models import (
    Product,
    ProductSearchQuery,
    SearchQuery,
)


class AmazonPipeline:

    def process_item(self, item: AmazonProductScraperItem, spider):
        adapter: ItemAdapter = ItemAdapter(item)
        if isinstance(item, AmazonProductScraperItem):
            # Fetch the search query and the search index.
            query = item.pop('search_query')
            search_index = item.pop('search_index')

            # Check if ASIN already exists.
            if Product.already_exists(asin=adapter['asin']):
                # Update the existing product.
                product: Product = Product.get_product(asin=adapter['asin'])
                # Update only price for now.
                product.price = adapter['price']
                product.save()
            else:
                item['ecommerce_site'] = Product.EcommerceSite.AMAZON

                # Create a new product.
                product = item.save()

            # Check if SearchQuery already exists.
            search_query, created = SearchQuery.objects.get_or_create(
                query=query)
            ic(search_query)
            # Check if ProductSearchQuery already exists.
            if ProductSearchQuery.objects.filter(
                    product=product, search_query=search_query).exists():
                product_search_query: ProductSearchQuery = ProductSearchQuery.objects.get(
                    product=product, search_query=search_query)
                # Update search_index.
                product_search_query.search_index = search_index
                product_search_query.save()
            else:
                ProductSearchQuery.objects.create(product=product,
                                                  search_query=search_query,
                                                  search_index=search_index)
        return item


class BizbazarPipeline:

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        if isinstance(item, BizbazarProductScraperItem):
            # Fetch the search query and the search index.
            query = item.pop('search_query')
            search_index = item.pop('search_index')
            # Check if ASIN already exists.
            if Product.already_exists(code=adapter['code']):
                # Update the existing product.
                product: Product = Product.get_product(code=adapter['code'])
                # Update only price for now.
                product.price = adapter['price']
                product.save()
            else:
                item['ecommerce_site'] = Product.EcommerceSite.BIZBAZAR
                product = item.save()

                # Check if SearchQuery already exists.
                search_query, created = SearchQuery.objects.get_or_create(
                    query=query)
                ic(search_query)
                # Check if ProductSearchQuery already exists.
                if ProductSearchQuery.objects.filter(
                        product=product, search_query=search_query).exists():
                    product_search_query: ProductSearchQuery = ProductSearchQuery.objects.get(
                        product=product, search_query=search_query)
                    # Update search_index.
                    product_search_query.search_index = search_index
                    product_search_query.save()
                else:
                    ProductSearchQuery.objects.create(product=product,
                                                      search_query=search_query,
                                                      search_index=search_index)
        return item


class DarazPipeline:

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        if isinstance(item, DarazProductScraperItem):
            # Fetch the search query and the search index.
            query = item.pop('search_query')
            search_index = item.pop('search_index')
            # Check if ASIN already exists.
            if Product.already_exists(sku=adapter['sku']):
                # Update the existing product.
                product: Product = Product.get_product(sku=adapter['sku'])
                # Update only price for now.
                product.price = adapter['price']
                product.save()
            else:
                item['ecommerce_site'] = Product.EcommerceSite.DARAZ
                product = item.save()

                # Check if SearchQuery already exists.
                search_query, created = SearchQuery.objects.get_or_create(
                    query=query)
                ic(search_query)
                # Check if ProductSearchQuery already exists.
                if ProductSearchQuery.objects.filter(
                        product=product, search_query=search_query).exists():
                    product_search_query: ProductSearchQuery = ProductSearchQuery.objects.get(
                        product=product, search_query=search_query)
                    # Update search_index.
                    product_search_query.search_index = search_index
                    product_search_query.save()
                else:
                    ProductSearchQuery.objects.create(product=product,
                                                      search_query=search_query,
                                                      search_index=search_index)
        return item


class SastodealPipeline:

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        if isinstance(item, SastoDealProductScraperItem):
            # Fetch the search query and the search index.
            query = item.pop('search_query')
            search_index = item.pop('search_index')
            # Check if ASIN already exists.
            if Product.already_exists(sku=adapter['sku']):
                # Update the existing product.
                product: Product = Product.get_product(sku=adapter['sku'])
                # Update only price for now.
                product.price = adapter['price']
                product.save()
            else:
                item['ecommerce_site'] = Product.EcommerceSite.SASTODEAL
                product = item.save()

                # Check if SearchQuery already exists.
                search_query, created = SearchQuery.objects.get_or_create(
                    query=query)
                ic(search_query)
                # Check if ProductSearchQuery already exists.
                if ProductSearchQuery.objects.filter(
                        product=product, search_query=search_query).exists():
                    product_search_query: ProductSearchQuery = ProductSearchQuery.objects.get(
                        product=product, search_query=search_query)
                    # Update search_index.
                    product_search_query.search_index = search_index
                    product_search_query.save()
                else:
                    ProductSearchQuery.objects.create(product=product,
                                                      search_query=search_query,
                                                      search_index=search_index)
        return item
