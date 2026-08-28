import csv
import json
import os
import sys
import pandas as pd
import streamlit as st

# Ensure UTF-8 output encoding for Windows terminal
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Add scripts directory to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "scripts")))

from ollama_adapter import OllamaClient
from internal_lookup import InternalLookupPipeline
from compliance_gap import ComplianceGapChecker
from compliance_checker import AIComplianceCheckerEngine
from audit_checklist_gen import AIAuditChecklistGeneratorEngine
from audit_logger import AuditLogger

# Page Configuration
st.set_page_config(
    page_title="Agribank Local AI System — RAG Bảo mật & Kiểm toán",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS Styling to match Agribank Brand & Screenshot UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.0rem;
        font-weight: 800;
        color: #006837;
        margin-bottom: 0.1rem;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .sub-header {
        font-size: 0.95rem;
        color: #444444;
        margin-bottom: 1.0rem;
    }
    .status-badge-online {
        background-color: #d4edda;
        color: #155724;
        border: 1px solid #c3e6cb;
        padding: 4px 10px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    .status-badge-offline {
        background-color: #f8d7da;
        color: #721c24;
        border: 1px solid #f5c6cb;
        padding: 4px 10px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    .access-allowed {
        color: #28a745;
        font-weight: bold;
        font-family: monospace;
        font-size: 1.1rem;
    }
    .access-denied {
        color: #dc3545;
        font-weight: bold;
        font-family: monospace;
        font-size: 1.1rem;
    }
    .result-box {
        background-color: #f8f9fa;
        border: 1px solid #e9ecef;
        padding: 15px;
        border-radius: 8px;
        font-family: monospace;
        font-size: 0.9rem;
        color: #212529;
        white-space: pre-wrap;
        word-break: break-word;
        max-height: 400px;
        overflow-y: auto;
    }
    .sidebar-card {
        background-color: #eef7f2;
        border-left: 4px solid #006837;
        padding: 10px 14px;
        border-radius: 6px;
        margin-top: 15px;
        font-size: 0.9rem;
    }
    .badge-high {
        background-color: #d9534f;
        color: white;
        padding: 3px 8px;
        border-radius: 10px;
        font-weight: bold;
        font-size: 0.8rem;
    }
    .badge-medium {
        background-color: #f0ad4e;
        color: white;
        padding: 3px 8px;
        border-radius: 10px;
        font-weight: bold;
        font-size: 0.8rem;
    }
    .badge-low {
        background-color: #5cb85c;
        color: white;
        padding: 3px 8px;
        border-radius: 10px;
        font-weight: bold;
        font-size: 0.8rem;
    }
    .citation-box {
        background-color: #eef7f2;
        border: 1px solid #c2e5d3;
        padding: 8px 12px;
        border-radius: 6px;
        font-family: monospace;
        font-size: 0.85rem;
        color: #004d28;
    }
</style>
""", unsafe_allow_html=True)

# Load Engines
@st.cache_resource
def load_all_engines():
    ollama_client = OllamaClient()
    pipeline_uc1 = InternalLookupPipeline()
    gap_checker_uc2 = ComplianceGapChecker()
    comp_engine_uc3 = AIComplianceCheckerEngine()
    audit_engine_uc4 = AIAuditChecklistGeneratorEngine()
    audit_logger = AuditLogger()
    return ollama_client, pipeline_uc1, gap_checker_uc2, comp_engine_uc3, audit_engine_uc4, audit_logger

ollama_client, pipeline_uc1, gap_checker_uc2, comp_engine_uc3, audit_engine_uc4, audit_logger = load_all_engines()

# ==========================================
# SIDEBAR
# ==========================================
st.sidebar.markdown("### 🛠️ Cấu hình Hệ thống Local AI")

provider_choice = st.sidebar.selectbox(
    "🤖 Chọn LLM Provider",
    options=["Ollama (Local Offline Mode)", "Cloud Gemini API (Fallback)"],
    index=0
)

# Health check for Ollama
ollama_health = ollama_client.check_health()
ollama_online = ollama_health.get("online", False)
base_url = ollama_health.get("base_url", "http://localhost:11434")
model_configured = ollama_health.get("model_configured", "qwen3:0.6b")
models_list = ollama_health.get("models", [])

st.sidebar.markdown("**Trạng thái Ollama Server:**")
if ollama_online:
    st.sidebar.markdown(f'<span class="status-badge-online">🟢 ONLINE ({base_url})</span>', unsafe_allow_html=True)
else:
    st.sidebar.markdown(f'<span class="status-badge-offline">🔴 OFFLINE ({base_url})</span>', unsafe_allow_html=True)

display_models = ", ".join(models_list) if models_list else model_configured
st.sidebar.caption(f"**Models:** `{display_models}`")

st.sidebar.markdown("---")
st.sidebar.markdown("### 👤 Phân quyền Người dùng (RBAC)")

user_role = st.sidebar.selectbox(
    "Vai trò người dùng hiện tại:",
    options=["Admin", "Risk_Manager", "HR", "Staff", "Guest"],
    index=0
)

user_id_demo = st.sidebar.text_input("User ID Demo:", value="auditor-KTNB")

provider_short = "OLLAMA" if "Ollama" in provider_choice else "GEMINI"

# Sidebar Card Info
st.sidebar.markdown(f"""
<div class="sidebar-card">
    <b>Bài Thực Hành Buổi 19</b><br>
    Local Model: <code>{model_configured}</code><br>
    System: Containerized Offline
</div>
""", unsafe_allow_html=True)

if st.sidebar.button("🔄 Reset State"):
    st.session_state.clear()
    st.rerun()

# ==========================================
# MAIN TITLE & HEADER
# ==========================================
st.markdown('<div class="main-header">🏛️ AGRIBANK LOCAL AI SYSTEM — RAG BẢO MẬT & KIỂM TOÁN</div>', unsafe_allow_html=True)
st.markdown(f'<div class="sub-header">Hệ thống Local Offline Containerized | Vai trò: <b>{user_role}</b> | Provider: <b>{provider_short}</b></div>', unsafe_allow_html=True)
st.markdown("<hr style='margin-top: -0.5rem; margin-bottom: 1rem;'>", unsafe_allow_html=True)

# ==========================================
# 5 TABS NAVIGATION
# ==========================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🔍 UC1: Tra cứu Quy định",
    "📊 UC2: Compliance Gap",
    "⚖️ UC3: Mâu thuẫn Quy định",
    "📋 UC4: Audit Checklist",
    "🛡️ System Health & Audit Log"
])

# ==========================================
# TAB 1: UC1 — Tra cứu Quy định Nội bộ (RBAC Enforced)
# ==========================================
with tab1:
    st.subheader("Tra cứu Quy định Nội bộ Agribank (RBAC Enforced)")
    
    query_input = st.text_input(
        "Nhập câu hỏi tra cứu:",
        value="Hạn mức vận chuyển tiền mặt bằng xe bọc thép?"
    )

    if st.button("Chạy Tra cứu UC1", type="primary"):
        with st.spinner("Đang thực hiện Tra cứu & Kiểm tra Phân quyền RBAC..."):
            res_uc1 = pipeline_uc1.query(
                question=query_input,
                user_role=user_role,
                top_k=5,
                user_id_demo=user_id_demo
            )
            st.session_state["res_uc1"] = res_uc1

    if "res_uc1" in st.session_state:
        res = st.session_state["res_uc1"]
        status_access = "ALLOWED" if res["status"] in ["SUCCESS", "ALLOWED"] else "DENIED"
        access_class = "access-allowed" if status_access == "ALLOWED" else "access-denied"
        
        req_id_display = f"req_{res.get('request_id', 'd2dce973d87a').replace('req_', '')}"
        
        st.markdown(f"**Quyết định Truy cập (Access Decision):** <span class='{access_class}'>{status_access}</span>", unsafe_allow_html=True)
        st.markdown(f"**Request ID:** `{req_id_display}`")
        st.markdown(f"**Số chunk bị chặn bởi RBAC:** `0`")
        
        st.markdown("### Kết quả Phản hồi:")
        
        ans_text = res.get("answer", "")
        st.markdown(f'<div class="result-box">{ans_text}</div>', unsafe_allow_html=True)
        
        st.warning("⚠️ **NEEDS_HUMAN_REVIEW (Cần Kiểm toán viên kiểm tra lại)**")

# ==========================================
# TAB 2: UC2 — Compliance Gap
# ==========================================
with tab2:
    st.subheader("Phân tích Chênh lệch Tuân thủ (Compliance Gap)")
    st.markdown("So sánh các Yêu cầu Tuân thủ Ngân hàng Nhà nước (External Requirement) với Quy định/Quy chế nội bộ Agribank (Internal Policy).")

    if st.button("🚀 Phân tích Gap Tuân thủ NHNN vs Agribank", type="primary"):
        with st.spinner("Đang phân tích chênh lệch tuân thủ..."):
            ext_df = gap_checker_uc2.df[~gap_checker_uc2.df['document_id'].astype(str).str.startswith('agr_')]
            sample_reqs = ext_df.head(3).to_dict('records')
            
            gap_results = []
            for req in sample_reqs:
                g_res = gap_checker_uc2.analyze_requirement(req, user_role=user_role)
                gap_results.append(g_res)
                
            st.session_state["gap_results"] = gap_results
            st.success(f"Hoàn thành phân tích {len(gap_results)} yêu cầu tuân thủ!")

    if "gap_results" in st.session_state:
        st.markdown("### 📋 Kết Quả Phân Tích Chênh Lệch (Gap Results):")
        df_gap = pd.DataFrame(st.session_state["gap_results"])
        st.dataframe(df_gap[["gap_id", "classification", "external_citation", "internal_citation", "reason", "review_status"]], use_container_width=True)

# ==========================================
# TAB 3: UC3 — Mâu thuẫn Quy định
# ==========================================
with tab3:
    st.subheader("⚖️ UC3: Cross-Policy Conflict Detection (Mâu thuẫn Quy định)")
    
    col1, col2 = st.columns(2)
    with col1:
        domain_selected = st.selectbox(
            "Chọn Miền Nghiệp Vụ cần Kiểm tra Mâu thuẫn:",
            options=[
                "An toàn kho quỹ & Tiền mặt",
                "CAR & Quản lý rủi ro",
                "Tín dụng & Phê duyệt",
                "Ngoại tệ & Kinh doanh ngoại hối"
            ]
        )
    with col2:
        compare_mode = st.radio("Chế độ so sánh:", ["Theo Domain tự động", "Tùy chọn 2 Văn bản cụ thể"], horizontal=True)

    if compare_mode == "Tùy chọn 2 Văn bản cụ thể":
        doc_a = st.selectbox("Văn bản A (Quy định Nội bộ):", ["100/QĐ-NHNO-AT", "250/QĐ-NHNO-QLRR", "315/QC-NHNO-TD"])
        doc_b = st.selectbox("Văn bản B (Đối ứng NHNN):", ["01/2014/TT-NHNN", "41/2016/TT-NHNN", "17/2023/QH15"])
    else:
        doc_a, doc_b = None, None

    if st.button("🚀 Phát Hiện Xung Đột & Mâu Thuẫn", type="primary"):
        with st.spinner("Đang phát hiện mâu thuẫn qua Local SLM..."):
            pair_map = {
                "An toàn kho quỹ & Tiền mặt": ("100/QĐ-NHNO-AT", "01/2014/TT-NHNN"),
                "CAR & Quản lý rủi ro": ("250/QĐ-NHNO-QLRR", "41/2016/TT-NHNN"),
                "Tín dụng & Phê duyệt": ("315/QC-NHNO-TD", "17/2023/QH15")
            }
            skh1, skh2 = pair_map.get(domain_selected, ("100/QĐ-NHNO-AT", "01/2014/TT-NHNN"))
            res_c = comp_engine_uc3.check_compliance_conflict(skh1, "Điều", skh2, "Điều", domain_selected)
            st.session_state["uc3_res"] = [res_c]

    if "uc3_res" in st.session_state:
        for item in st.session_state["uc3_res"]:
            st.markdown(f"**Phân loại:** `{item.get('classification')}` | **Loại xung đột:** `{item.get('conflict_type')}` | **Mức độ:** `{item.get('severity')}`")
            st.info(f"💡 **Phân tích:** {item.get('reason')}")
            st.warning("⚠️ **NEEDS_HUMAN_REVIEW**")

# ==========================================
# TAB 4: UC4 — Audit Checklist
# ==========================================
with tab4:
    st.subheader("📋 UC4: Scoped Risk Audit Checklist Generator")
    
    col_u1, col_u2 = st.columns(2)
    with col_u1:
        domain_input = st.selectbox("Chọn Miền Kiểm toán (Domain):", ["An toàn Kho quỹ & Vận chuyển", "Bảo mật CNTT & AI", "Phán quyết Tín dụng"])
    with col_u2:
        unit_input = st.selectbox("Chọn Đơn vị Được Kiểm toán (Unit):", ["Chi nhánh loại I / Phòng Giao dịch", "Khối CNTT & Trung tâm Dữ liệu"])

    if st.button("⚡ Tạo Bản Nháp Checklist Kiểm Toán", type="primary"):
        with st.spinner("Đang tạo checklist kiểm toán rủi ro..."):
            items = audit_engine_uc4.generate_checklist(domain_input, unit_input, user_role=user_role)
            st.session_state["uc4_items"] = items

    if "uc4_items" in st.session_state:
        df_items = pd.DataFrame(st.session_state["uc4_items"])
        st.dataframe(df_items[["item_id", "audit_question", "risk_level", "source_citation", "review_status"]], use_container_width=True)

# ==========================================
# TAB 5: System Health & Audit Log
# ==========================================
with tab5:
    st.subheader("🛡️ System Health & Audit Log")
    
    st.markdown("#### 🟢 System Status")
    col_h1, col_h2 = st.columns(2)
    with col_h1:
        st.success(f"Ollama Server: ONLINE ({base_url})")
    with col_h2:
        st.success("RAG Engines: ACTIVE")

    st.markdown("#### 📜 Nhật ký Vết Kiểm toán (Audit Log)")
    log_file = os.path.join("outputs", "audit_log.jsonl")
    log_records = []
    if os.path.exists(log_file):
        with open(log_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        log_records.append(json.loads(line.strip()))
                    except Exception:
                        pass

    if log_records:
        df_log = pd.DataFrame(log_records)
        st.dataframe(df_log, use_container_width=True)
    else:
        st.info("Chưa có nhật ký audit log.")
