import pandas as pd
from bert_score import score as bert_score
from rouge_score import rouge_scorer

_BS_CACHE: dict[tuple[str, str], float] = {}


def compute_rouge_per_article(preds: list[str], refs: list[str]) -> dict[str, list[float]]:
    # Tính ROUGE-1/2/L F1 cho từng bài báo (bài rỗng gán 0.0)
    scorer = rouge_scorer.RougeScorer(["rouge1", "rouge2", "rougeL"], use_stemmer=False)
    scores = {"rouge1_f1": [], "rouge2_f1": [], "rougeL_f1": []}

    for p, r in zip(preds, refs):
        if not p or not r:
            for k in scores:
                scores[k].append(0.0)
            continue
        res = scorer.score(r, p)
        scores["rouge1_f1"].append(float(res["rouge1"].fmeasure))
        scores["rouge2_f1"].append(float(res["rouge2"].fmeasure))
        scores["rougeL_f1"].append(float(res["rougeL"].fmeasure))

    return scores


def compute_bertscore_per_article(
    preds: list[str],
    refs: list[str],
    batch_size: int = 32,
    bert_scorer=None,
) -> list[float]:
    # Chỉ chấm mới các cặp (pred, ref) chưa có trong bộ nhớ đệm để tránh tính lặp khi dò tham số
    out = [0.0] * len(preds)
    valid_idx = [i for i, (p, r) in enumerate(zip(preds, refs)) if p and r]
    if not valid_idx:
        return out

    miss = list({(preds[i], refs[i]) for i in valid_idx if (preds[i], refs[i]) not in _BS_CACHE})
    if miss:
        mp = [pair[0] for pair in miss]
        mr = [pair[1] for pair in miss]
        if bert_scorer is not None:
            _, _, f1 = bert_scorer.score(mp, mr, batch_size=batch_size)
        else:
            _, _, f1 = bert_score(mp, mr, lang="vi", batch_size=batch_size, verbose=False)
        for pair, val in zip(miss, f1.tolist()):
            _BS_CACHE[pair] = float(val)

    for i in valid_idx:
        out[i] = _BS_CACHE[(preds[i], refs[i])]
    return out


def score_per_article(
    preds: list[str],
    refs: list[str],
    batch_size: int = 32,
    bert_scorer=None,
) -> pd.DataFrame:
    # Trả về bảng điểm 4 chỉ số F1 cho từng bài báo
    scores = compute_rouge_per_article(preds, refs)
    scores["bertscore_f1"] = compute_bertscore_per_article(preds, refs, batch_size=batch_size, bert_scorer=bert_scorer)
    return pd.DataFrame(scores)


def evaluate_predictions(
    preds: list[str],
    refs: list[str],
    batch_size: int = 32,
    bert_scorer=None,
) -> dict[str, float]:
    # Tính trung bình 4 chỉ số F1 trên toàn bộ tập dự đoán
    df = score_per_article(preds, refs, batch_size=batch_size, bert_scorer=bert_scorer)
    return {col: float(df[col].mean()) for col in df.columns}
