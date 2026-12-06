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


def download_specific(url, content=False):
    client = HTTPClient()

    scraper = ArticleScraper(client)

    storage = ArticleStorage()

    crawler = VNExpressCrawler(None, scraper, storage)

    path = crawler.crawl_specific(url)

    if not content:
        return path

    with path.open("r", encoding="utf-8", newline="") as file:
        return file.read()


def download_structured(url):

    content = download_specific(url, content=True)

    lines = content.splitlines()

    title_at = next((i for i, line in enumerate(lines) if line.strip()), None)

    if title_at is None:
        return {"title": "", "sapo": "", "body": ""}

    title = lines[title_at].strip()

    sapo_at = next(
        (i for i in range(title_at + 1, len(lines)) if lines[i].strip()), None
    )

    if sapo_at is None:
        return {"title": title, "sapo": "", "body": ""}

    sapo = lines[sapo_at].strip()

    body = "\n".join(lines[sapo_at + 1 :]).strip()

    return {"title": title, "sapo": sapo, "body": body}



