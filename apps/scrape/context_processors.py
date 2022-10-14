from .models import Product


def dashboard(request):
    daraz_product_count = Product.daraz_products().count()
    bizbazar_product_count = Product.bizbazar_products().count()
    sastodeal_product_count = Product.sastodeal_products().count()
    amazon_product_count = Product.amazon_products().count()
    last_scraped_products = Product.objects.order_by('-accessed_at')[:4]

    return {
        'daraz_product_count': daraz_product_count,
        'bizbazar_product_count': bizbazar_product_count,
        'sastodeal_product_count': sastodeal_product_count,
        'amazon_product_count': amazon_product_count,
        'last_scraped_products': last_scraped_products,
    }
