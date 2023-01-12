import contextlib

from django.utils import timezone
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
    VendorProduct, 
    Vendor,
    Match,
    MatchedProduct
)


def link_to_search_query(product, query, search_index):
    # Check if SearchQuery already exists.
    try:
        search_query = SearchQuery.objects.get(query=query)
    except SearchQuery.DoesNotExist:
        search_query = SearchQuery.objects.create(
            query=query, last_scraped_at=timezone.now())
    # Check if ProductSearchQuery already exists.
    if ProductSearchQuery.objects.filter(product=product,
                                         search_query=search_query).exists():
        product_search_query: ProductSearchQuery = ProductSearchQuery.objects.get(
            product=product, search_query=search_query)
        # Update search_index.
        product_search_query.search_index = search_index
        product_search_query.save()
    else:
        ProductSearchQuery.objects.create(product=product,
                                          search_query=search_query,
                                          search_index=search_index)
    search_query.is_searched = True
    search_query.save()


def link_to_vendor(product, site):
    vendor_name = product.vendor
    # Check if vendor already exists.
    try:
        vendor = Vendor.objects.get(name=vendor_name)
    except Vendor.DoesNotExist:
        vendor = Vendor.objects.create(name=vendor_name, site=site)

    # Link only if VendorProduct doesn't exist.
    if not VendorProduct.objects.filter(product=product,
                                        vendor=vendor).exists():
        VendorProduct.objects.create(product=product,
                                     vendor=vendor)


def update_search_query_last_scraped_at(query):
    with contextlib.suppress(SearchQuery.DoesNotExist):
        search_query = SearchQuery.objects.get(query=query)
        search_query.last_scraped_at = timezone.now()
        search_query.save()

def match_product(id):
    vendor_match = False
    brand_match = False
    product: Product = Product.get_product(id=id)
    # Getting all products which have similar name
    products = Product.objects.filter(name = product.name)
    products = products.exclude(id = product.id)

    # Getting product brand
    brand1 = getBrandName(product.brand, product.ecommerce_site)
    if products != []:
        for pro in products:
            mat_pro1 = MatchedProduct.objects.filter(product_one_id = product.id)
            mat_pro1 = mat_pro1.filter(product_two_id = pro.id)
            mat_pro2 = MatchedProduct.objects.filter(product_one_id = pro.id)
            mat_pro2 = mat_pro2.filter(product_two_id = product.id)
            brand2 = getBrandName(pro.brand, pro.ecommerce_site)
            if ((brand1 != '' and brand2 != '') and (brand1.lower() == brand2.lower())):
                brand_match = True
            
            if product.vendor.lower() == pro.vendor.lower():
                vendor_match = True
            if mat_pro1.count() == 0 and mat_pro2.count() == 0:
                match = Match.objects.filter(name = pro.name).first()
                if match == None:
                    match = Match.objects.create(name = pro.name)
                    # print (match.id)
                MatchedProduct.objects.create(product_one = product, product_two = pro, match = match, is_brand_match = brand_match, is_vendor_match = vendor_match, is_match = True)

def getBrandName(brand, site):
    brand_last = ''
    if brand != None:
        if site == 'BIZBAZAR':
            brand1 = brand.split(',')
            brand_last = brand1[1].replace("]","")
            brand_last = brand_last.replace("'","")
        elif site == 'SASTODEAL':
            brand1 = brand.split("'")
            brand_last = brand1[1]
        elif site == 'AMAZON':
            brand1 = brand.split("'")
            brand_last = brand1[1]
    return brand_last

class AmazonPipeline:

    @staticmethod
    def process_item(item: AmazonProductScraperItem, spider):
        adapter: ItemAdapter = ItemAdapter(item)
        if isinstance(item, AmazonProductScraperItem):
            # Fetch the search query and the search index.
            query = item.pop('search_query')
            search_index = item.pop('search_index')

            update_search_query_last_scraped_at(query)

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
                link_to_search_query(product, query, search_index)
                link_to_vendor(product, Vendor.EcommerceSite.AMAZON)

            # Calling match product function
            match_product(product.id)
            
        return item


class BizbazarPipeline:

    @staticmethod
    def process_item(item, spider):
        adapter = ItemAdapter(item)
        if isinstance(item, BizbazarProductScraperItem):
            # Fetch the search query and the search index.
            query = item.pop('search_query')
            search_index = item.pop('search_index')

            update_search_query_last_scraped_at(query)

            # Check if Code already exists.
            if Product.already_exists(code=adapter['code']):
                # Update the existing product.
                product: Product = Product.get_product(code=adapter['code'])
                # Update only price for now.
                product.price = adapter['price']
                product.save()
            else:
                item['ecommerce_site'] = Product.EcommerceSite.BIZBAZAR
                product = item.save()
                link_to_search_query(product, query, search_index)
                link_to_vendor(product, Vendor.EcommerceSite.BIZBAZAR)

             # Calling match product function
            match_product(product.id)
        return item


class DarazPipeline:

    @staticmethod
    def process_item(item, spider):
        adapter = ItemAdapter(item)
        if isinstance(item, DarazProductScraperItem):
            # Fetch the search query and the search index.
            query = item.pop('search_query')
            search_index = item.pop('search_index')

            update_search_query_last_scraped_at(query)

            # Check if SKU already exists.
            if Product.already_exists(sku=adapter['sku']):
                # Update the existing product.
                product: Product = Product.get_product(sku=adapter['sku'])
                # Update only price for now.
                product.price = adapter['price']
                product.save()
            else:
                item['ecommerce_site'] = Product.EcommerceSite.DARAZ
                product = item.save()
                link_to_search_query(product, query, search_index)
                link_to_vendor(product, Vendor.EcommerceSite.DARAZ)

             # Calling match product function
            match_product(product.id)
        return item


class SastodealPipeline:

    @staticmethod
    def process_item(item, spider):
        adapter = ItemAdapter(item)
        if isinstance(item, SastoDealProductScraperItem):
            # Fetch the search query and the search index.
            query = item.pop('search_query')
            search_index = item.pop('search_index')

            update_search_query_last_scraped_at(query)

            # Check if SKU already exists.
            if Product.already_exists(sku=adapter['sku']):
                # Update the existing product.
                product: Product = Product.get_product(sku=adapter['sku'])
                # Update only price for now.
                product.price = adapter['price']
                product.save()
            else:
                item['ecommerce_site'] = Product.EcommerceSite.SASTODEAL
                product = item.save()
                link_to_search_query(product, query, search_index)
                link_to_vendor(product, Vendor.EcommerceSite.SASTODEAL)

             # Calling match product function
            match_product(product.id)
        return item
