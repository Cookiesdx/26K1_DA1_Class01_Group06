import re
from copy import deepcopy
from bs4 import BeautifulSoup


class ArticleScraper:


    REMOVE_SELECTORS = [

        "script",
        "style",
        "iframe",

        "ul.list-news",
        "ul.link_content",

        ".item_quiz",
        ".box_comment",
        ".widget",
        ".mb20",
        ".block_ads",

        "h1.title-detail",
        "p.description",
    ]



    def __init__(self, client):

        self.client = client



    def scrape(self, url):

        html = self.client.get_text(
            url
        )


        soup = BeautifulSoup(
            html,
            "lxml"
        )


        article = soup.select_one(
            "article.fck_detail"
        )


        if not article:

            raise RuntimeError(
                "Missing article body"
            )


        title = self.get_text(
            soup,
            "h1.title-detail"
        )


        summary = self.get_text(
            soup,
            "p.description"
        )


        body = deepcopy(
            article
        )


        self.clean(
            body
        )


        content = body.get_text(
            "\n",
            strip=True
        )


        content = self.normalize(
            content
        )


        return {

            "title": title,

            "url": url,

            "content":
                f"{title}\n\n"
                f"{summary}\n\n"
                f"{content}"

        }



    def get_text(
        self,
        soup,
        selector
    ):

        node = soup.select_one(
            selector
        )

        if node:

            return node.get_text(
                " ",
                strip=True
            )

        return ""



    def clean(self, body):

        for selector in self.REMOVE_SELECTORS:

            for node in body.select(
                selector
            ):

                node.decompose()



    def normalize(self, text):

        text = re.sub(
            r"\n{3,}",
            "\n\n",
            text
        )

        return text.strip()
