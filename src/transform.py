import os
import re
from pathlib import Path

import numpy as np
import torch
from sentence_transformers import SentenceTransformer
from underthesea import sent_tokenize, word_tokenize

DEFAULT_MODEL_NAME = "bkai-foundation-models/vietnamese-bi-encoder"
DEFAULT_MAX_CHUNK_LENGTH = 200
MIN_SENTENCE_LENGTH = 20

_model = None


def _get_model(model_name: str = DEFAULT_MODEL_NAME) -> SentenceTransformer:
    global _model
    if _model is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        _model = SentenceTransformer(model_name, device=device)
    return _model


def clean_basic_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def tokenize_text(text: str) -> str:
    return word_tokenize(text, format="text")


def chunk_text(
    text: str, max_chunk_length: int = DEFAULT_MAX_CHUNK_LENGTH
) -> list[str]:
    sentences = sent_tokenize(text)
    chunks = []
    current_chunk = ""

    for sentence in sentences:
        if len(sentence) < MIN_SENTENCE_LENGTH:
            continue
        if len(current_chunk) + len(sentence) <= max_chunk_length:
            current_chunk += sentence + " "
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = sentence + " "
    if current_chunk:
        chunks.append(current_chunk.strip())
    return chunks


def embed_texts(
    texts: list[str], model: SentenceTransformer | None = None
) -> np.ndarray:
    encoder = model if model is not None else _get_model()
    return encoder.encode(texts)


def embed_text(text: str, model: SentenceTransformer | None = None) -> np.ndarray:
    encoder = model if model is not None else _get_model()
    return encoder.encode(text)


def split_title(text: str) -> tuple[str, str]:
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if line.strip():
            return line.strip(), "\n".join(lines[index + 1 :])
    return "", text


def load_news_dataset(path: str | os.PathLike) -> list[dict]:
    root = Path(path).expanduser()
    if root.is_file():
        single_file = True
        base = root.parent
        files = [root]
    elif root.is_dir():
        single_file = False
        base = root
        files = sorted(root.rglob("*.txt"))
    else:
        raise FileNotFoundError(f"No such file or directory: {root}")

    records = []
    for file in files:
        if single_file:
            category = ""
        else:
            rel_parts = file.relative_to(base).parts
            category = rel_parts[0] if len(rel_parts) > 1 else file.parent.name
        title, body = split_title(file.read_text(encoding="utf-8"))
        records.append(
            {
                "category": category,
                "path": str(file),
                "title": title,
                "text": body,
            }
        )
    return records


def prepare_document(
    text: str, max_chunk_length: int = DEFAULT_MAX_CHUNK_LENGTH
) -> dict:
    clean_text = clean_basic_text(text)
    tokenized_text = tokenize_text(clean_text)
    chunks = chunk_text(tokenized_text, max_chunk_length)
    chunk_embeddings = embed_texts(chunks)
    doc_embedding = embed_text(tokenized_text)
    return {
        "clean_text": clean_text,
        "tokenized_text": tokenized_text,
        "chunks": chunks,
        "chunk_embeddings": chunk_embeddings,
        "doc_embedding": doc_embedding,
    }
