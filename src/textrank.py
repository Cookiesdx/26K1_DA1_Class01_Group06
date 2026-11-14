import networkx as nx
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def extract_with_textrank(
    chunk_embs,
    chunks: list[str],
    top_n: int = 3,
    threshold: float = 0.1,
    max_iter: int = 1000,
    tol: float = 1e-4,
) -> list[str]:
    sim_matrix = cosine_similarity(chunk_embs)
    adjacency_matrix = np.where(sim_matrix > threshold, sim_matrix, 0)
    nx_graph = nx.from_numpy_array(adjacency_matrix)
    scores = nx.pagerank(nx_graph, max_iter=max_iter, tol=tol)
    ranked_sentences = sorted(
        ((scores[i], s, i) for i, s in enumerate(chunks)), reverse=True
    )

    top_n_ranked = ranked_sentences[:top_n]
    top_n_ranked.sort(key=lambda x: x[2])
    return [s for score, s, idx in top_n_ranked]
