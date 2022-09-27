import psycopg2
from decouple import config
from icecream import ic

from ecommerce.items import ProductScraperItem


class AmazonPipeline:

    def __init__(self):
        # Connect to an existing database.
        db_name = config('PG_DB_NAME')
        db_user = config('PG_DB_USER')
        db_password = config('PG_DB_PASSWORD')
        db_host = config('PG_DB_HOST')
        db_port = config('PG_DB_PORT')
        self.connection = psycopg2.connect(
            database=db_name,
            user=db_user,
            password=db_password,
            host=db_host,
            port=db_port,
        )

        # Open a cursor to perform database operations.
        self.cursor = self.connection.cursor()

        # We will Connect to scrape_product table.
        self.db_table = 'scrape_product'

    def process_item(self, item: ProductScraperItem, spider):
        name = item['name']
        price = item['price']
        rating = item['rating']
        rating_count = item['rating_count']
        link = item['link']
        asin = item['asin']
        vendor = item['vendor']

        ic(type(name))

        # Insert data into the table.
        self.cursor.execute(
            """ INSERT INTO scrape_product (name, price, rating, rating_count, link, asin, vendor, ecommerce_site)VALUES ( %s, %s, %s, %s, %s, %s, %s, %s)""",
            (
                name,
                price,
                rating,
                rating_count,
                link,
                asin,
                vendor,
                'AMAZON',
            ))

        # Make the changes to the database persistent.
        self.connection.commit()

        return

    def close_spider(self, spider):
        # Close communication with the database.
        self.cursor.close()
        self.connection.close()
