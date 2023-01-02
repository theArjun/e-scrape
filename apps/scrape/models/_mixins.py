from ..exceptions import ProductException


class ScrapeMixin:

    @classmethod
    def already_exists(cls, asin=None, sku=None, code=None, name=None):
        if asin:
            return cls.objects.filter(asin=asin).exists()
        elif sku:
            return cls.objects.filter(sku=sku).exists()
        elif code:
            return cls.objects.filter(code=code).exists()
        elif name:
            return cls.objects.filter(name=name).exists()
        return False

    @classmethod
    def get_product(cls, asin=None, sku=None, code=None, name=None, id=None):
        if asin:
            return cls.objects.filter(asin=asin).first()
        elif sku:
            return cls.objects.filter(sku=sku).first()
        elif code:
            return cls.objects.filter(code=code).first()
        elif name:
            return cls.objects.filter(name=name).first()
        elif id:
            return cls.objects.filter(id=id).first()
        return None

    @classmethod
    def daraz_products(cls):
        return cls.objects.filter(ecommerce_site=cls.EcommerceSite.DARAZ)

    @classmethod
    def bizbazar_products(cls):
        return cls.objects.filter(ecommerce_site=cls.EcommerceSite.BIZBAZAR)

    @classmethod
    def sastodeal_products(cls):
        return cls.objects.filter(ecommerce_site=cls.EcommerceSite.SASTODEAL)

    @classmethod
    def amazon_products(cls):
        return cls.objects.filter(ecommerce_site=cls.EcommerceSite.AMAZON)

    @classmethod
    def get_products(cls, ecommerce_site):
        if ecommerce_site == cls.EcommerceSite.DARAZ:
            return cls.daraz_products()
        elif ecommerce_site == cls.EcommerceSite.BIZBAZAR:
            return cls.bizbazar_products()
        elif ecommerce_site == cls.EcommerceSite.SASTODEAL:
            return cls.sastodeal_products()
        elif ecommerce_site == cls.EcommerceSite.AMAZON:
            return cls.amazon_products()
        else:
            raise ProductException('Unknown Ecommerce Site.')
