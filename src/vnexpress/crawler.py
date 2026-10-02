import time

from .config import VNExpressConfig


class VNExpressCrawler:


    def __init__(
        self,
        rss,
        scraper,
        storage
    ):

        self.rss = rss

        self.scraper = scraper

        self.storage = storage



    def crawl_all(
        self,
        delay=1
    ):

        saved = []


        for category in VNExpressConfig.RSS_CATEGORIES:

            print(
                f"[{category}]"
            )


            articles = (
                self.rss.fetch_category(
                    category
                )
            )


            for item in articles:

                try:

                    article = (
                        self.scraper.scrape(
                            item["url"]
                        )
                    )


                    path = (
                        self.storage.save(
                            article,
                            category
                        )
                    )


                    saved.append(
                        path
                    )


                    print(
                        "saved:",
                        path
                    )


                    time.sleep(
                        delay
                    )


                except Exception as e:

                    print(
                        "error:",
                        e
                    )


        return saved

    def crawl_specific(
        self,
        url,
        category="unspecified",
        delay=1
    ):
    # Crawl specific page with provided url, optional category
        saved = []


        try:

            article = (
                self.scraper.scrape(
                    url
                )
            )


            path = (
                self.storage.save(
                    article,
                    category
                )
            )


            saved.append(
                path
            )


            print(
                "saved:",
                path
            )


            time.sleep(
                delay
            )


        except Exception as e:

            print(
                "error:",
                e
            )


        return saved