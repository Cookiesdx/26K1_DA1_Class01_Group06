from .client import HTTPClient
from .rss import RSSBrowser
from .scraper import ArticleScraper
from .storage import ArticleStorage
from .crawler import VNExpressCrawler


def download_all():

    client = HTTPClient()

    rss = RSSBrowser(client)

    scraper = ArticleScraper(client)

    storage = ArticleStorage()

    crawler = VNExpressCrawler(rss, scraper, storage)

    files = crawler.crawl_all()

    print(f"Total saved: {len(files)}")


def download_specific(url):
    client = HTTPClient()

    scraper = ArticleScraper(client)

    storage = ArticleStorage()

    crawler = VNExpressCrawler("", scraper, storage)

    files = crawler.crawl_specific(url)

    print(f"Total saved: {len(files)}")
