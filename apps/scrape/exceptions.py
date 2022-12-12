class ProductException(Exception):
    pass


class ProductAlreadyExists(ProductException):
    pass

class MatchedProductException(ProductException):
    pass