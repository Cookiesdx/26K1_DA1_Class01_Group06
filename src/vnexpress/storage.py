import re
import hashlib
from pathlib import Path


class ArticleStorage:

    def __init__(self, root="./output/vnexpress"):

        self.root = Path(root)

        self.root.mkdir(parents=True, exist_ok=True)

    def path_for(self, article, category):

        folder = self.root / category

        filename = self.clean_filename(article["title"])

        uid = hashlib.md5(article["url"].encode()).hexdigest()[:8]

        return folder / f"{filename}-{uid}.txt"

    def save(self, article, category):

        path = self.path_for(article, category)

        path.parent.mkdir(parents=True, exist_ok=True)

        if path.exists():
            return path

        path.write_text(article["content"], encoding="utf-8")

        return path

    def clean_filename(self, text):

        text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)

        text = re.sub(r"\s+", "-", text)

        return text[:120]
