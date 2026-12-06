import re
from underthesea import sent_tokenize, word_tokenize


def segment_text(text: str) -> str:
    if not text or not isinstance(text, str):
        return ""
    # Chuẩn hóa khoảng trắng và tách từ nối gạch dưới cho PhoBERT
    clean = re.sub(r"\s+", " ", text).strip()
    return word_tokenize(clean, format="text")


def split_and_filter_sentences(text: str, min_words: int = 6, max_words: int = 80) -> list[str]:
    if not text or not isinstance(text, str):
        return []
    # Chuẩn hóa khoảng trắng và tách câu từ nội dung bài báo
    clean = re.sub(r"\s+", " ", text).strip()
    raw_sents = sent_tokenize(clean)

    sents = []
    seen = set()
    for s in raw_sents:
        s = s.strip()
        key = s.lower()
        if key in seen:
            continue
        seen.add(key)

        # Lọc câu theo ngưỡng độ dài từ
        n_words = len(s.split())
        if min_words <= n_words <= max_words:
            sents.append(s)

    return sents
