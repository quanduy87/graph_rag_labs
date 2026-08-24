import os
import sys
import pandas as pd
import streamlit as st

# Ensure buoi_14 directory is in sys.path
buoi14_dir = os.path.dirname(os.path.abspath(__file__))
if buoi14_dir not in sys.path:
    sys.path.insert(0, buoi14_dir)

from src.secure_retriever import SecureRetriever
from src.config import SYSTEM_ROLES

st.set_page_config(
    page_title="Secure RAG RBAC Search — Buổi 15",
    page_icon="🛡️",
    layout="wide"
)

# Initialize Secure Retriever with caching
@st.cache_resource
def load_secure_retriever():
    return SecureRetriever()

try:
    retriever = load_secure_retriever()
except Exception as e:
    st.error(f"Lỗi khởi tạo Secure Retriever: {e}")
    st.stop()

# Custom CSS for security badges
st.markdown("""
<style>
    .sec-badge-hr { background-color: #ff4b4b; color: white; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 0.85rem; }
    .sec-badge-risk { background-color: #ffaa00; color: black; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 0.85rem; }
    .sec-badge-staff { background-color: #0088ff; color: white; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 0.85rem; }
    .sec-badge-public { background-color: #28a745; color: white; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 0.85rem; }
    .filter-banner { background-color: #fff3cd; border-left: 5px solid #ffebaa; padding: 10px; margin-bottom: 15px; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# Header
st.title("🛡️ Secure RAG Search with RBAC — Buổi 15")
st.caption("Hệ thống Tìm kiếm An toàn (Role-Based Access Control) ở mức Dữ liệu & Retrieval Pipeline")

# Sidebar Controls
st.sidebar.header("🔑 Cấu hình Phân quyền (RBAC)")
user_roles = st.sidebar.multiselect(
    "Vai trò của bạn (Your Roles):",
    options=SYSTEM_ROLES,
    default=["Guest"],
    help="Chọn một hoặc nhiều vai trò người dùng để trải nghiệm cơ chế lọc quyền truy cập dữ liệu."
)

st.sidebar.markdown("---")
st.sidebar.header("⚙️ Cấu hình Tìm kiếm")
method = st.sidebar.selectbox(
    "Phương pháp Retrieval:",
    ["Hybrid + Rerank", "BM25", "Dense", "Hybrid", "Graph Cypher"],
    index=0
)
top_k = st.sidebar.slider("Số lượng kết quả (Top-k):", min_value=1, max_value=20, value=5)

# Role summary in sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("### 📋 Phân cấp Vai trò")
st.sidebar.markdown("""
- **Admin**: Quyền cao nhất, xem toàn bộ hệ thống.
- **HR**: Quyền xem nhân sự, ngạch bậc lương, thưởng.
- **Risk_Manager**: Quyền xem quản trị rủi ro, nợ xấu, hạn mức.
- **Staff**: Cán bộ nhân viên (quy định chung & vận hành).
- **Guest**: Khách hàng / Công khai (thông tin công bố).
""")

# Main Query Input Section
st.subheader("❓ Nhập câu hỏi truy vấn")

# Sample Query Quick Pickers
sample_query = st.selectbox(
    "💡 Chọn câu hỏi mẫu để thử nghiệm RBAC:",
    [
        "Tùy chỉnh...",
        "Quy định thưởng hiệu suất và ngạch bậc lương nhân sự năm 2026",
        "Hạn mức rủi ro tín dụng và trích lập dự phòng nợ nhóm 3",
        "Thời gian làm việc và niêm yết tại các chi nhánh Agribank",
        "Quy trình xử lý an toàn thông tin khi xảy ra sự cố rò rỉ dữ liệu"
    ]
)

default_text = "Thời gian làm việc và niêm yết tại các chi nhánh Agribank"
if sample_query != "Tùy chỉnh...":
    default_text = sample_query

query_input = st.text_input("Câu hỏi tìm kiếm:", value=default_text)

if st.button("🔎 Tìm kiếm An toàn", type="primary") or query_input:
    if not query_input.strip():
        st.warning("Vui lòng nhập câu hỏi trước khi tìm kiếm.")
        st.stop()

    active_roles = user_roles if user_roles else ["Guest"]
    
    # Execute Secure Search
    res_payload = retriever.retrieve(
        query=query_input,
        user_roles=active_roles,
        top_k=top_k,
        method=method
    )

    results = res_payload["results"]
    filtered_out = res_payload["filtered_out_count"]
    total_authorized = res_payload["total_authorized_chunks"]
    hints = res_payload["graph_hints"]

    st.markdown("---")

    # Metrics Summary Bar
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Tệp Vai trò Đóng vai", ", ".join(active_roles))
    with m2:
        st.metric("Tập Chunks Cho phép", f"{total_authorized} chunks")
    with m3:
        st.metric("Số Chunks Bị Ẩn (Lọc quyền)", f"{filtered_out} chunks", delta=f"-{filtered_out}", delta_color="inverse")
    with m4:
        st.metric("Kết quả Trả về (Top-K)", len(results))

    if filtered_out > 0:
        st.warning(f"🔒 **Bảo mật**: Đã chủ động lọc bỏ **{filtered_out}** đoạn văn bản do tài khoản hiện tại (`{', '.join(active_roles)}`) không có quyền truy cập!")

    st.subheader(f"📊 Kết quả Tìm kiếm với Phương pháp `{method}`")

    if not results:
        st.info("Không tìm thấy dữ liệu phù hợp thuộc quyền truy cập của bạn.")
    else:
        for idx, item in enumerate(results, 1):
            chunk_id = item.get("chunk_id", f"CHUNK_{idx}")
            doc_id = item.get("document_id") or item.get("doc_id", "N/A")
            allowed = item.get("allowed_roles", "Public")
            score = item.get("score", 0.0)
            sec_grp = item.get("security_group", "Public_General")
            text = item.get("text", item.get("content", ""))

            # Role Tag Badge styling
            badge_class = "sec-badge-public"
            if "HR" in allowed and "Guest" not in allowed:
                badge_class = "sec-badge-hr"
            elif "Risk_Manager" in allowed and "Guest" not in allowed:
                badge_class = "sec-badge-risk"
            elif "Staff" in allowed and "Guest" not in allowed:
                badge_class = "sec-badge-staff"

            with st.container():
                st.markdown(f"""
                <div style="border:1px solid #e0e0e0; border-radius:8px; padding:12px; margin-bottom:12px; background-color: #fafafa;">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <h4 style="margin:0;">#{idx}. [{chunk_id}] — Doc ID: {doc_id}</h4>
                        <span class="{badge_class}">Quyền xem: [{allowed}]</span>
                    </div>
                    <p style="margin-top:6px; margin-bottom:6px; color:#555;"><b>Độ tương đồng (Score):</b> <code>{score:.4f}</code> | <b>Phân nhóm bảo mật:</b> <code>{sec_grp}</code></p>
                    <div style="background-color:white; padding:10px; border-radius:4px; border:1px solid #eee;">
                        {text}
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # Authorized Graph Hints Section
    if hints:
        st.markdown("---")
        st.subheader("🕸️ Graph Hints — Liên kết Đồ thị An toàn (Secure Graph Citation)")
        hints_df = pd.DataFrame(hints)
        st.dataframe(hints_df, use_container_width=True)
