import os


def search_product(provider, query, limit=15):
    os.system(
        f'scrapy crawl {provider} -a query="{query}" -a limit={str(limit)}')
