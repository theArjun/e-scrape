# # A list of products that we want to search for.
from enum import Enum


ECOMMERCE_SITES = {
    'Daraz':
        'https://www.daraz.com.np/catalog/?q={}&_keyori=ss&from=input&spm=a2a0e.11779170.search.go.287d2d2bXtniyJ',
    'Sastodeal':
        'https://www.sastodeal.com/catalogsearch/result/?q={}',
    'Bizbazar':
        'https://bizbazar.com.np/?match=all&subcats=Y&pcode_from_q=Y&pshort=Y&pfull=Y&pname=Y&pkeywords=Y&search_performed=Y&q={}&dispatch=products.search',
    'Amazon':
        'https://www.amazon.in/s?k={}&sprefix=%2Caps%2C220&ref=nb_sb_ss_recent_1_0_recent'
}


class Site(Enum):
    DARAZ = "Daraz"
    SASTODEAL = "Sastodeal"
    BIZBAZAR = "Bizbazar"
    AMAZON = "Amazon"

    def __str__(self):
        return self.value


__all__ = [
    'ECOMMERCE_SITES',
    'Site',
]
