from .client import HTTPClient
from .rss import RSSBrowser
from .scraper import ArticleScraper
from .storage import ArticleStorage
from .crawler import VNExpressCrawler



def main():

    client = HTTPClient()

    rss = RSSBrowser(
        client
    )

    scraper = ArticleScraper(
        client
    )

    storage = ArticleStorage()


    crawler = VNExpressCrawler(
        rss,
        scraper,
        storage
    )


    files = crawler.crawl_all()


    print(
        f"Total saved: {len(files)}"
    )



if __name__ == "__main__":

    main()
