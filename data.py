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
    'Daraz': 'https://www.daraz.com.np/catalog/?q={}&_keyori=ss&from=search_history',
}


class Site(Enum):
    DARAZ = "Daraz"

    def __str__(self):
        return self.value


__all__ = ['PRODUCT_NAME_LIST', 'ECOMMERCE_SITES', 'Site',]
