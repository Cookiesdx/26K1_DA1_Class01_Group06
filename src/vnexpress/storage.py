import re
import hashlib
from pathlib import Path



class ArticleStorage:


    def __init__(
        self,
        root="./temp/vnexpress"
    ):

        self.root = Path(
            root
        )

        self.root.mkdir(
            parents=True,
            exist_ok=True
        )



    def save(
        self,
        article,
        category
    ):

        folder = (
            self.root
            /
            category
        )

        folder.mkdir(
            parents=True,
            exist_ok=True
        )


        filename = (
            self.clean_filename(
                article["title"]
            )
        )


        uid = hashlib.md5(
            article["url"].encode()
        ).hexdigest()[:8]


        path = (
            folder
            /
            f"{filename}-{uid}.txt"
        )


        path.write_text(
            article["content"],
            encoding="utf-8"
        )


        return path



    def clean_filename(self, text):

        text = re.sub(
            r"[^\w\s-]",
            "",
            text,
            flags=re.UNICODE
        )

        text = re.sub(
            r"\s+",
            "-",
            text
        )

        return text[:120]
