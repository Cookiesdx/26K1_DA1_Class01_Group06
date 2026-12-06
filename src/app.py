import sys
from pathlib import Path

import streamlit as st

SRC_DIR = str(Path(__file__).resolve().parent)
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from summary import SUPPORTED_MODELS, load_model, summarize
from vnexpress import download_structured


@st.cache_resource(show_spinner=False)
def get_encoder():
    return load_model()


@st.cache_data(show_spinner="Đang tải bài báo và tóm tắt...")
def summarize_article(url: str, model_name: str, top_n: int):
    article = download_structured(url)
    encoder = None if model_name == "lead" else get_encoder()

    summary_text = summarize(
        text=article["body"],
        encoder=encoder,
        title=article["title"],
        sapo=article["sapo"],
        top_n=int(top_n),
        model=model_name,
    )
    return article["title"], article["sapo"], article["body"], summary_text


st.title("Tóm tắt bài báo VnExpress")

model_col, sentence_col = st.columns(2)
model_name = model_col.selectbox(
    "Chọn mô hình",
    SUPPORTED_MODELS,
    format_func=lambda m: f"{m} (Khuyến nghị)" if m == "hybrid_rank" else m,
)
top_n = sentence_col.number_input("Số câu tóm tắt", min_value=1, value=3, step=1)

url = st.text_input("Dán link bài báo VnExpress:", placeholder="https://vnexpress.net/...")
summarize_clicked = st.button("Tóm tắt", type="primary")

if summarize_clicked:
    if not url.strip():
        st.warning("Vui lòng dán link bài báo trước khi tóm tắt.")
    else:
        try:
            title, sapo, body, summary_text = summarize_article(url.strip(), model_name, top_n)

            st.subheader(title)
            if sapo:
                st.caption(sapo)

            st.markdown("### Bản tóm tắt")
            st.success(summary_text or "Không trích xuất được câu tóm tắt phù hợp.")

            with st.expander("Xem nội dung bài gốc"):
                st.write(body)
        except Exception as e:
            st.error(f"Không thể xử lý bài báo: {e}")
