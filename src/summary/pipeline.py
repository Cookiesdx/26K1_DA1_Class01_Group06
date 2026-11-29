import warnings

from .algorithms import run_hybrid_rank, run_lead_n, run_mmr, run_textrank
from .config import load_config
from .embedder import encode_sentences
from .preprocess import split_and_filter_sentences

SUPPORTED_MODELS = ("hybrid_rank", "textrank", "mmr", "lead")


def summarize(
    text: str,
    encoder=None,
    title: str = "",
    sapo: str = "",
    top_n: int | None = None,
    model: str | None = None,
) -> str:
    """
    Chạy luồng tóm tắt văn bản tiếng Việt từ A -> Z, trả về duy nhất chuỗi tóm tắt.

    Tham số:
        text: Nội dung bài báo cần tóm tắt.
        encoder: Mô hình Bi-Encoder đã nạp từ load_model() (nếu thiếu sẽ cảnh báo và chạy 'lead').
        title: Tiêu đề bài báo (tùy chọn).
        sapo: Đoạn sapo mở bài (tùy chọn).
        top_n: Số câu tóm tắt cần trích xuất (mặc định lấy từ src/config.yaml = 3).
        model: Thuật toán ('hybrid_rank', 'textrank', 'mmr', 'lead').
    """
    cfg = load_config()
    general = cfg["general"]
    optimal = cfg["optimal_params"]

    selected_model = (model or general["default_model"]).strip().lower()
    if selected_model not in SUPPORTED_MODELS:
        raise ValueError(
            f"Mô hình '{selected_model}' không hợp lệ. Hỗ trợ: {', '.join(SUPPORTED_MODELS)}"
        )

    k = general["default_top_n"] if top_n is None else top_n

    # 1. Tách và lọc câu từ bài báo
    sents = split_and_filter_sentences(
        text,
        min_words=general["min_words"],
        max_words=general["max_words"],
    )
    if not sents:
        return ""

    # 2. Nếu chọn 'lead' -> lấy top_n câu đầu tiên, không cần chạy PhoBERT
    if selected_model == "lead":
        idx = run_lead_n(sents, top_n=k)
        return " ".join(sents[i] for i in idx)

    # 3. Nếu thiếu encoder -> phát cảnh báo chuẩn Python và fallback về 'lead'
    if encoder is None:
        warnings.warn(
            f"[summarize] Chưa truyền encoder cho mô hình '{selected_model}' -> tự động chuyển sang 'lead'.",
            RuntimeWarning,
            stacklevel=2,
        )
        idx = run_lead_n(sents, top_n=k)
        return " ".join(sents[i] for i in idx)

    # Nếu số câu hợp lệ <= top_n -> trả về toàn bộ câu hiện có theo thứ tự gốc
    if len(sents) <= k:
        idx = run_lead_n(sents, top_n=k)
        return " ".join(sents[i] for i in idx)

    # 4. Mã hóa các câu ứng viên bằng Bi-Encoder
    vecs = encode_sentences(encoder, sents)
    params = optimal[selected_model]

    # 5. Chạy thuật toán chọn câu từ src/algorithms.py
    if selected_model == "textrank":
        idx = run_textrank(vecs, top_n=k, threshold=params["threshold"])
    else:
        # Gộp biến tổng tiêu đề + sapo; nếu rỗng để None để algorithms._get_anchor tự lấy trung bình toàn bài
        anchor_text = f"{title or ''} {sapo or ''}".strip()
        anchor_vec = encode_sentences(encoder, [anchor_text])[0] if anchor_text else None

        if selected_model == "mmr":
            idx = run_mmr(
                vecs,
                anchor_vec=anchor_vec,
                top_n=k,
                diversity=params["diversity"],
            )
        else:  # hybrid_rank
            idx = run_hybrid_rank(
                vecs,
                anchor_vec=anchor_vec,
                top_n=k,
                diversity=params["diversity"],
                threshold=params["threshold"],
                w_tr=params["w_tr"],
                w_cos=params["w_cos"],
                w_pos=params["w_pos"],
                pos_decay=params["pos_decay"],
            )

    # 6. Ghép các câu được chọn theo đúng thứ tự xuất hiện gốc
    return " ".join(sents[i] for i in idx)
