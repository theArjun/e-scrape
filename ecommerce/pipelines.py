from itemadapter import ItemAdapter

from ecommerce.items import ProductScraperItem
from scrape.models import Product


class AmazonPipeline:

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        if isinstance(item, ProductScraperItem):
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
