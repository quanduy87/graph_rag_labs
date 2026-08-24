import os
import sys
import pandas as pd
import streamlit as st

# Ensure buoi_14 directory is in sys.path
buoi14_dir = os.path.dirname(os.path.abspath(__file__))
if buoi14_dir not in sys.path:
    sys.path.insert(0, buoi14_dir)

from src.retriever import RAGRetriever

st.set_page_config(
    page_title="RAG Hybrid Search — Buổi 14",
    page_icon="🔍",
    layout="wide"
)

# Initialize Retriever with caching
@st.cache_resource
def load_retriever():
    return RAGRetriever()

try:
    retriever = load_retriever()
except Exception as e:
    st.error(f"Lỗi khởi tạo Retriever: {e}")
    st.stop()

# Header
st.title("🔍 RAG Hybrid Search — Buổi 14")
st.caption("Hệ thống Tìm kiếm Lai (Hybrid Search + Reranking + Mini Knowledge Graph Hints)")

# Sidebar Controls
st.sidebar.header("⚙️ Cấu hình Tìm kiếm")
method = st.sidebar.selectbox(
    "Phương pháp Retrieval:",
    ["BM25", "Dense", "Hybrid", "Hybrid + Rerank"],
    index=3
)
top_k = st.sidebar.slider("Số lượng kết quả (Top-k):", min_value=1, max_value=20, value=5)

# Main Query Section
st.subheader("❓ Nhập câu hỏi truy vấn")
query_input = st.text_input(
    "Câu hỏi:",
    value="Cán bộ nhân viên xếp loại Hoàn thành xuất sắc nhiệm vụ được thưởng bao nhiêu tháng lương?",
    placeholder="Nhập câu hỏi của bạn..."
)

search_btn = st.button("🔎 Tìm kiếm", type="primary")

if search_btn or query_input:
    if not query_input.strip():
        st.warning("Vui lòng nhập câu hỏi trước khi tìm kiếm.")
        st.stop()
        
    st.markdown("---")
    st.subheader(f"📊 Kết quả Tìm kiếm với phương pháp: `{method}` (Top-{top_k})")
    
    before_df = None
    after_df = None
    results_df = None
    
    if method == "BM25":
        results_df = retriever.search_bm25(query_input, top_k=top_k)
    elif method == "Dense":
        results_df = retriever.search_dense(query_input, top_k=top_k)
    elif method == "Hybrid":
        results_df = retriever.search_hybrid(query_input, top_k=top_k)
    elif method == "Hybrid + Rerank":
        before_df, after_df = retriever.search_hybrid_rerank(query_input, top_k=top_k)
        results_df = after_df

    # Comparison view for Hybrid + Rerank
    if method == "Hybrid + Rerank" and before_df is not None and after_df is not None:
        st.markdown("### 🔄 So sánh Thứ hạng: BEFORE RERANK vs AFTER RERANK")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 1️⃣ BEFORE RERANK (Hybrid RRF Top-5)")
            b_display = before_df[['chunk_id', 'document_id', 'so_ky_hieu', 'score']].reset_index(drop=True)
            b_display.index += 1
            b_display.columns = ['Chunk ID', 'Doc ID', 'Số kí hiệu', 'RRF Score']
            st.dataframe(b_display, use_container_width=True)
            
        with col2:
            st.markdown("#### 2️⃣ AFTER RERANK (Re-scored Top-5)")
            a_display = after_df[['chunk_id', 'document_id', 'so_ky_hieu', 'score']].reset_index(drop=True)
            a_display.index += 1
            a_display.columns = ['Chunk ID', 'Doc ID', 'Số kí hiệu', 'Rerank Score']
            st.dataframe(a_display, use_container_width=True)
            
        st.markdown("---")

    # Detailed Result Cards
    st.markdown("### 📄 Danh sách Chunk Kết quả")
    
    doc_ids_retrieved = []
    
    for rank, (_, row) in enumerate(results_df.iterrows(), 1):
        doc_id = str(row['document_id'])
        doc_ids_retrieved.append(doc_id)
        chunk_id = str(row['chunk_id'])
        score = row.get('score', 0.0)
        title = row.get('title', 'N/A')
        so_ky_hieu = row.get('so_ky_hieu', '')
        doc_type = row.get('document_type', '')
        effective_date = row.get('effective_date', '')
        status = row.get('status', '')
        text = str(row['text'])
        
        # Build Citation string
        citation = f"📌 **Trích dẫn**: [{doc_type}] {title}"
        if so_ky_hieu and so_ky_hieu != 'nan':
            citation += f" | Số/KH: `{so_ky_hieu}`"
        if effective_date and effective_date != 'nan':
            citation += f" | Hiệu lực từ: {effective_date}"
        if status and status != 'nan':
            citation += f" ({status})"

        with st.expander(f"**#{rank} | Chunk: {chunk_id} | Doc ID: {doc_id} | Score: {score:.4f}**", expanded=(rank == 1)):
            st.markdown(citation)
            
            # Show RRF details if Hybrid
            if 'bm25_rank' in row and 'dense_rank' in row:
                b_r = row['bm25_rank'] if pd.notnull(row['bm25_rank']) else 'N/A'
                d_r = row['dense_rank'] if pd.notnull(row['dense_rank']) else 'N/A'
                rrf_s = row.get('rrf_score', 'N/A')
                st.info(f"📊 **Hybrid Details**: BM25 Rank: `{b_r}` | Dense Rank: `{d_r}` | RRF Score: `{rrf_s}`")
                
            st.text_area(
                f"Nội dung Chunk ({chunk_id}):",
                value=text,
                height=180,
                key=f"text_{chunk_id}_{rank}"
            )

    # Graph Hints Section
    st.markdown("---")
    st.subheader("🕸️ Graph Hints (Mini Knowledge Graph Metadata)")
    
    graph_hints = retriever.get_graph_hints(doc_ids_retrieved)
    if graph_hints:
        st.success(f"Tìm thấy {len(graph_hints)} quan hệ giữa các tài liệu liên quan:")
        hints_df = pd.DataFrame(graph_hints)
        hints_df.columns = ["Document Gốc", "Document Liên Quan", "Mô tả Quan hệ", "Mã Quan hệ (Type)"]
        st.table(hints_df)
    else:
        st.info("ℹ️ Không tìm thấy liên kết quan hệ trực tiếp trong dữ liệu Relationships cho các văn bản này (Neo4j sẵn sàng cho truy vấn 2-hop đầy đủ).")
