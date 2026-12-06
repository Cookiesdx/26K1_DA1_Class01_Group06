import time
from urllib.parse import urlparse, urlunparse

from .config import VNExpressConfig


def _validate_article_url(url):
    candidate = url.strip()
    if not candidate:
        raise ValueError("URL is empty")
    parsed = urlparse(candidate)
    if parsed.scheme not in ("http", "https"):
        raise ValueError(f"Unsupported URL scheme: {parsed.scheme or '(none)'}")
    host = (parsed.hostname or "").lower().rstrip(".")
    if host not in VNExpressConfig.ARTICLE_HOSTS:
        raise ValueError(f"Not a VNExpress article URL: {host or '(no host)'}")
    if parsed.path.startswith("/rss/") or parsed.path.endswith(".rss"):
        raise ValueError("Expected an article URL, not an RSS feed")
    if host == "www.vnexpress.net":
        parsed = parsed._replace(netloc="vnexpress.net")
    return urlunparse(parsed)


class VNExpressCrawler:

    def __init__(self, rss, scraper, storage):

        self.rss = rss

        self.scraper = scraper

        self.storage = storage

    def crawl_all(self, delay=1):

        saved = []

        for category in VNExpressConfig.RSS_CATEGORIES:

            print(f"[{category}]")

            articles = self.rss.fetch_category(category)

            for item in articles:

                try:

                    article = self.scraper.scrape(item["url"])

                    path = self.storage.path_for(article, category)

                    if path.exists():
                        print(f"Existing download detected, skipping: {item['url']}")
                    else:
                        self.storage.save(article, category)
                        saved.append(path)
                        print("saved:", path)

                    time.sleep(delay)

                except Exception as e:

                    print("error:", e)

        return saved

    def crawl_specific(self, url, category="unspecified"):

        url = _validate_article_url(url)

        article = self.scraper.scrape(url)

        path = self.storage.path_for(article, category)

        if path.exists():
            print(f"Existing download detected, skipping: {url}")
        else:
            self.storage.save(article, category)
            print("saved:", path)

        return path
