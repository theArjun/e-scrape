from dataclasses import dataclass
from datetime import datetime


@dataclass
class ProductData:
    name: str = None
    price: float = None
    vendor_name: str = None
    ratings: float = None
    reviews_count: int = None
    search_count: int = None
    accessed_timestamp: datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    accessed_url: str = None
