import numpy as np
import torch
from sentence_transformers import SentenceTransformer

from .preprocess import segment_text


def load_model(model_name: str = "bkai-foundation-models/vietnamese-bi-encoder") -> SentenceTransformer:
    # Tự động chọn GPU nếu có, ngược lại dùng CPU
    device = "cuda" if torch.cuda.is_available() else "cpu"
    return SentenceTransformer(model_name, device=device)


def encode_sentences(model: SentenceTransformer, sents: list[str], batch_size: int = 64) -> np.ndarray:
    if not sents:
        return np.empty((0, model.get_sentence_embedding_dimension()), dtype=np.float32)

    # Tách từ tiếng Việt trước khi đưa vào PhoBERT
    seg_sents = [segment_text(s) for s in sents]
    # Encode và chuẩn hóa vector L2
    vecs = model.encode(
        seg_sents,
        batch_size=batch_size,
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    return np.asarray(vecs, dtype=np.float32)
