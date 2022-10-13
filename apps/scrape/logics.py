import argparse
import os


def search_product(provider, query, limit=15, plus=False):
    if plus:
        os.system(
            f'scrapy crawl {provider} -a query="{query}" -a limit={limit} -a plus=True'
        )
    else:
        os.system(
            f'scrapy crawl {provider} -a query="{query}" -a limit={str(limit)}')
    # from scrapy.crawler import CrawlerRunner
    # from scrapy.utils.project import get_project_settings

    # crawler = CrawlerRunner(settings=get_project_settings())
    # crawler.crawl(provider, query=query, limit=limit)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Search for a product')
    parser.add_argument('provider', type=str, help='Provider name')
    parser.add_argument('query', type=str, help='Product name')
    args = parser.parse_args()
    search_product(args.provider, args.query)
