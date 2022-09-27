from .models import Product


def dashboard(request):
    daraz_product_count = Product.daraz_products().count()
    bizbazar_product_count = Product.bizbazar_products().count()
    sastobazar_product_count = Product.sastobazar_products().count()
    amazon_product_count = Product.amazon_products().count()

    return {
        'daraz_product_count': daraz_product_count,
        'bizbazar_product_count': bizbazar_product_count,
        'sastobazar_product_count': sastobazar_product_count,
        'amazon_product_count': amazon_product_count,
    }
