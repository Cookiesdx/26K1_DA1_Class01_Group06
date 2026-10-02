import feedparser

from .config import VNExpressConfig


class RSSBrowser:


    def __init__(self, client):

        self.client = client

        self.cache = set()



    def fetch_category(self, category):

        rss = (
            VNExpressConfig.SITE
            + "/"
            + VNExpressConfig.RSS_CATEGORIES[category]
        )


        xml = self.client.get_text(
            rss
        )


        feed = feedparser.parse(
            xml
        )


        result = []


        for item in feed.entries:

            title = item.get(
                "title",
                ""
            ).strip()

            url = item.get(
                "link",
                ""
            ).strip()


            if not title or not url:
                continue


            if url in self.cache:
                continue


            self.cache.add(url)


            result.append(
                {
                    "title": title,
                    "url": url,
                    "category": category
                }
            )


        return result
