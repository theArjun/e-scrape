from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings


process = CrawlerProcess(get_project_settings())


def run_spider(spider):
    process.crawl(spider)
    process.start()
