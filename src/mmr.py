import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def extract_with_mmr(
    doc_emb,
    chunk_embs,
    chunks: list[str],
    top_n: int = 3,
    diversity: float = 0.5,
) -> list[str]:
    word_doc_similarity = cosine_similarity(chunk_embs, doc_emb.reshape(1, -1))
    word_similarity = cosine_similarity(chunk_embs)

    keywords_idx = [int(np.argmax(word_doc_similarity))]
    candidates_idx = [i for i in range(len(chunks)) if i != keywords_idx[0]]

    for _ in range(min(top_n - 1, len(candidates_idx))):
        candidate_similarities = word_doc_similarity[candidates_idx, :]
        target_similarities = np.max(
            word_similarity[candidates_idx][:, keywords_idx], axis=1
        )

        mmr_score = (1 - diversity) * candidate_similarities.reshape(
            -1
        ) - diversity * target_similarities.reshape(-1)
        mmr_idx = candidates_idx[int(np.argmax(mmr_score))]

        keywords_idx.append(mmr_idx)
        candidates_idx.remove(mmr_idx)

    keywords_idx.sort()
    return [chunks[idx] for idx in keywords_idx]
