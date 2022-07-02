# A list of products that we want to search for.
from enum import Enum

PRODUCT_NAME_LIST = [
    'Lightweight Travel Portable Shoes Organizer Shoe Bag Pouch Storage Bag',
    'Baseus GAMO One-Handed Gaming Keyboard Black',
    'Single Burner Electric Hot Plate Stove (12 Months Warranty )',
    'Foldable and Portable Multi-Purpose Laptop Table Stand/Study Table/Bed Table-Brown',
    'Beautiful Cotton Bedsheet',
    'Sea Green Long Semi Stitched Party Dress With Matching Shawl For Women',
]

# A dictionary.
ECOMMERCE_SITES = {
    'Bizbazar': 'https://bizbazar.com.np/?match=all&subcats=Y&pcode_from_q=Y&pshort=Y&pfull=Y&pname=Y&pkeywords=Y&dispatch=products.search&search_performed=Y&q={}',
    'Daraz': 'https://www.daraz.com.np/catalog/?q={}&_keyori=ss&from=search_history',
    'Sastodeal': 'https://www.sastodeal.com/catalogsearch/result/?q={}',
    'Hamrobazar': 'https://hamrobazaar.com/',
}


class Site(Enum):
    DARAZ = "Daraz"
    BIZBAZAR = "Bizbazar"
    SASTODEAL = "Sastodeal"

    def __str__(self):
        return self.value


__all__ = ['PRODUCT_NAME_LIST', 'ECOMMERCE_SITES', 'Site']


