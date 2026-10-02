import requests

from .config import VNExpressConfig


class HTTPClient:


    def __init__(self):

        self.session = requests.Session()

        self.session.headers.update(
            {
                "User-Agent":
                    VNExpressConfig.USER_AGENT
            }
        )


    def get_text(self, url):

        response = self.session.get(
            url,
            timeout=30
        )

        response.raise_for_status()

        response.encoding = "utf-8"

        return response.text
