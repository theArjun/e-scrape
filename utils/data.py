# A list of products that we want to search for.
from enum import Enum


ECOMMERCE_SITES = {
    'Daraz':
        'https://www.daraz.com.np/catalog/?q={}&_keyori=ss&from=input&spm=a2a0e.11779170.search.go.287d2d2bXtniyJ',
    'Sastodeal':
        'https://www.sastodeal.com/catalogsearch/result/?q={}'
}


class Site(Enum):
    DARAZ = "Daraz"

    def __str__(self):
        return self.value


__all__ = [
    'ECOMMERCE_SITES',
    'Site',
]
