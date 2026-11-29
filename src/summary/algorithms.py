import networkx as nx
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def _minmax_scale(scores: np.ndarray) -> np.ndarray:
    # Chuẩn hóa Min-Max về đoạn [0, 1]
    min_val = scores.min()
    max_val = scores.max()
    if max_val - min_val < 1e-12:
        return np.zeros_like(scores, dtype=np.float32)
    return ((scores - min_val) / (max_val - min_val)).astype(np.float32)


def _get_anchor(vecs: np.ndarray, anchor_vec: np.ndarray | None) -> np.ndarray:
    # Nếu không có anchor truyền vào thì lấy trung bình vector các câu (centroid)
    if anchor_vec is not None:
        return anchor_vec.reshape(1, -1)
    centroid = np.mean(vecs, axis=0)
    centroid = centroid / (np.linalg.norm(centroid) + 1e-12)
    return centroid.reshape(1, -1)


def _pagerank_scores(sim_matrix: np.ndarray, threshold: float) -> np.ndarray:
    # Chỉ giữ các cạnh có độ tương đồng > threshold và xóa đường chéo
    adj_matrix = np.where(sim_matrix > threshold, sim_matrix, 0.0)
    np.fill_diagonal(adj_matrix, 0.0)
    graph = nx.from_numpy_array(adj_matrix)
    scores_dict = nx.pagerank(graph, max_iter=1000, tol=1e-4)
    return np.array([scores_dict[i] for i in range(len(sim_matrix))], dtype=np.float32)


def _select_mmr(rel_scores: np.ndarray, pair_sim: np.ndarray, top_n: int, diversity: float) -> list[int]:
    n = len(rel_scores)
    if n <= top_n:
        return list(range(n))

    # Chọn câu đầu tiên có điểm liên quan cao nhất
    selected = [int(np.argmax(rel_scores))]
    candidates = [i for i in range(n) if i != selected[0]]

    # Lặp chọn câu cân bằng giữa độ liên quan và độ đa dạng
    for _ in range(top_n - 1):
        rel = rel_scores[candidates]
        div = np.max(pair_sim[candidates][:, selected], axis=1)
        mmr_score = (1.0 - diversity) * rel - diversity * div

        best_idx = candidates[int(np.argmax(mmr_score))]
        selected.append(best_idx)
        candidates.remove(best_idx)

    return sorted(selected)


def run_lead_n(sents: list[str], top_n: int = 3) -> list[int]:
    # Baseline vị trí: lấy top_n câu đầu tiên của bài báo
    return list(range(min(len(sents), top_n)))


def run_textrank(vecs: np.ndarray, top_n: int = 3, threshold: float = 0.2) -> list[int]:
    if len(vecs) <= top_n:
        return list(range(len(vecs)))

    # Tính ma trận Cosine giữa các câu PhoBERT rồi chạy PageRank
    sim_matrix = cosine_similarity(vecs)
    scores = _pagerank_scores(sim_matrix, threshold)
    idx = np.argsort(scores)[::-1][:top_n].tolist()
    return sorted(idx)


def run_mmr(vecs: np.ndarray, anchor_vec: np.ndarray | None = None, top_n: int = 3, diversity: float = 0.5) -> list[int]:
    if len(vecs) <= top_n:
        return list(range(len(vecs)))

    # Tính điểm liên quan với anchor và ma trận tương đồng giữa các câu
    anchor = _get_anchor(vecs, anchor_vec)
    doc_sim = cosine_similarity(vecs, anchor).reshape(-1)
    pair_sim = cosine_similarity(vecs)
    return _select_mmr(doc_sim, pair_sim, top_n, diversity)


def run_hybrid_rank(
    vecs: np.ndarray,
    anchor_vec: np.ndarray | None = None,
    top_n: int = 3,
    diversity: float = 0.1,
    threshold: float = 0.0,
    w_tr: float = 0.4,
    w_cos: float = 0.5,
    w_pos: float = 0.1,
    pos_decay: float = 0.5,
) -> list[int]:
    n = len(vecs)
    if n <= top_n:
        return list(range(n))

    # Tính điểm TextRank, độ tương đồng điểm neo (Anchor Sim) và trọng số vị trí 1 / (1 + pos_decay * i)
    pair_sim = cosine_similarity(vecs)
    anchor = _get_anchor(vecs, anchor_vec)
    tr_norm = _minmax_scale(_pagerank_scores(pair_sim, threshold))
    cos_norm = _minmax_scale(cosine_similarity(vecs, anchor).reshape(-1))
    pos_scores = np.array([1.0 / (1.0 + pos_decay * i) for i in range(n)], dtype=np.float32)

    # Cộng có trọng số 3 thành phần rồi đưa vào MMR
    rel_scores = w_tr * tr_norm + w_cos * cos_norm + w_pos * pos_scores
    return _select_mmr(rel_scores, pair_sim, top_n, diversity)
