from itemadapter import ItemAdapter

from ecommerce.items import (
    AmazonProductScraperItem,
    BizbazarProductScraperItem,
    DarazProductScraperItem,
    SastoDealProductScraperItem,
)
from scrape.models import Product


class AmazonPipeline:

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        if isinstance(item, AmazonProductScraperItem):
            # Check if ASIN already exists.
            if Product.already_exists(asin=adapter['asin']):
                # Update the existing product.
                product: Product = Product.get_product(asin=adapter['asin'])
                # Update only price for now.
                product.price = adapter['price']
                product.save()
            else:
                item['ecommerce_site'] = Product.EcommerceSite.AMAZON
                item['total_results'] = 1
                item.save()
        return item


class BizbazarPipeline:

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        if isinstance(item, BizbazarProductScraperItem):
            # Check if ASIN already exists.
            if Product.already_exists(asin=adapter['asin']):
                # Update the existing product.
                product: Product = Product.get_product(code=adapter['code'])
                # Update only price for now.
                product.price = adapter['price']
                product.save()
            else:
                item['ecommerce_site'] = Product.EcommerceSite.BIZBAZAR
                item['total_results'] = 1
                item.save()
        return item


class DarazPipeline:

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        if isinstance(item, DarazProductScraperItem):
            # Check if ASIN already exists.
            if Product.already_exists(asin=adapter['asin']):
                # Update the existing product.
                product: Product = Product.get_product(sku=adapter['sku'])
                # Update only price for now.
                product.price = adapter['price']
                product.save()
            else:
                item['ecommerce_site'] = Product.EcommerceSite.DARAZ
                item['total_results'] = 1
                item.save()
        return item


class SastodealPipeline:

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        if isinstance(item, SastoDealProductScraperItem):
            # Check if ASIN already exists.
            if Product.already_exists(asin=adapter['asin']):
                # Update the existing product.
                product: Product = Product.get_product(sku=adapter['sku'])
                # Update only price for now.
                product.price = adapter['price']
                product.save()
            else:
                item['ecommerce_site'] = Product.EcommerceSite.SASTOBAZAR
                item['total_results'] = 1
                item.save()
        return item
