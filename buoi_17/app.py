import csv
import json
import os
import sys
import pandas as pd
import streamlit as st

# Ensure UTF-8 output encoding for Windows terminal
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Add scripts directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "scripts")))

from compliance_checker import AIComplianceCheckerEngine
from audit_checklist_gen import AIAuditChecklistGeneratorEngine
from audit_logger import AuditLogger

# Page Configuration
st.set_page_config(
    page_title="Agribank AI Compliance & Audit System",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS Theme (Agribank Brand Green & Modern UI Cards)
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #006837;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #555555;
        margin-bottom: 1.5rem;
    }
    .stAlert {
        border-radius: 8px;
    }
    .conflict-card {
        background-color: #f8f9fa;
        border-left: 5px solid #006837;
        padding: 1.2rem;
        border-radius: 6px;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .badge-high {
        background-color: #d9534f;
        color: white;
        padding: 4px 10px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    .badge-medium {
        background-color: #f0ad4e;
        color: white;
        padding: 4px 10px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    .badge-low {
        background-color: #5cb85c;
        color: white;
        padding: 4px 10px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    .badge-review {
        background-color: #5bc0de;
        color: white;
        padding: 4px 10px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
    }
    .citation-box {
        background-color: #eef7f2;
        border: 1px solid #c2e5d3;
        padding: 8px 12px;
        border-radius: 6px;
        font-family: monospace;
        font-size: 0.9rem;
        color: #004d28;
    }
</style>
""", unsafe_allow_html=True)

# Instantiate Engines
@st.cache_resource
def load_engines():
    comp_engine = AIComplianceCheckerEngine()
    audit_engine = AIAuditChecklistGeneratorEngine()
    audit_logger = AuditLogger()
    return comp_engine, audit_engine, audit_logger

comp_engine, audit_engine, audit_logger = load_engines()

# Header Banner & System Warning
st.markdown('<div class="main-header">🏦 AGRIBANK AI COMPLIANCE & AUDIT GOVERNANCE SYSTEM</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Hệ thống AI So sánh Chéo Quy định (UC3) & Sinh Checklist Kiểm toán Rủi ro theo Phạm vi (UC4)</div>', unsafe_allow_html=True)

st.warning("⚠️ **DEMO SẢN PHẨM AI KIỂM TOÁN AGRIBANK** — Tất cả kết quả do AI gợi ý mang tính chất hỗ trợ tra cứu. Bắt buộc Kiểm toán viên / Chuyên gia Pháp chế rà soát và xác minh (`NEEDS_HUMAN_REVIEW`) trước khi ban hành báo cáo chính thức.")

# Sidebar Configuration
st.sidebar.image("https://www.agribank.com.vn/wps/wcm/connect/agribank/images/logo.png", use_container_width=True)
st.sidebar.title("⚙️ Cấu Hình Hệ Thống")

user_id_demo = st.sidebar.text_input("Mã người dùng (User ID):", value="auditor_lead_01")
user_role = st.sidebar.selectbox(
    "Vai trò người dùng (User Role / RBAC):",
    options=["Admin", "Risk_Manager", "KiemToanVien", "Staff"],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.subheader("📊 Trạng Thái Kết Nối Dữ Liệu")

internal_csv_path = os.path.join("data", "agribank_internal_policies.csv")
combined_csv_path = os.path.join("data", "chunks_combined_secure.csv")

if os.path.exists(internal_csv_path):
    st.sidebar.success("🟢 Quy định Nội bộ Agribank: Sẵn sàng (24 chunks / 10 văn bản)")
else:
    st.sidebar.error("🔴 Quy định Nội bộ Agribank: Chưa kết nối")

if os.path.exists(combined_csv_path):
    st.sidebar.success("🟢 Combined Secure Dataset: Sẵn sàng (811 chunks / 25 văn bản)")
else:
    st.sidebar.error("🔴 Combined Secure Dataset: Chưa kết nối")

st.sidebar.markdown("---")
if st.sidebar.button("🔄 Reset Session State"):
    st.session_state.clear()
    st.rerun()

if st.sidebar.button("🗑️ Clean Audit Log"):
    log_file = os.path.join("outputs", "audit_log.jsonl")
    if os.path.exists(log_file):
        with open(log_file, "w", encoding="utf-8") as f:
            f.write("")
    st.sidebar.info("Đã dọn dẹp log vết kiểm toán.")

# Main Application Tabs
tab1, tab2, tab3 = st.tabs([
    "🔍 UC3 — AI Compliance Checker",
    "📋 UC4 — AI Audit Checklist Gen",
    "📜 Audit Log & System Trail"
])

# ==========================================
# TAB 1: UC3 — AI Compliance Checker
# ==========================================
with tab1:
    st.subheader("🔍 AI Compliance Checker — Cross-Policy Conflict Detection")
    st.markdown("So sánh chéo giữa Văn bản Quy định Nội bộ Agribank với Thông tư/Luật Ngân hàng Nhà nước để phát hiện điểm xung đột, chồng chéo hoặc khác biệt hạn mức.")

    col1, col2 = st.columns([1, 1])
    with col1:
        domain_selected = st.selectbox(
            "Chọn Miền Nghiệp Vụ cần Kiểm tra Mâu thuẫn:",
            options=[
                "An toàn kho quỹ & Tiền mặt",
                "CAR & Quản lý rủi ro",
                "Tín dụng & Phê duyệt",
                "Ngoại tệ & Kinh doanh ngoại hối",
                "Mạng lưới & Chi nhánh",
                "CNTT, An toàn thông tin & AI"
            ]
        )
    with col2:
        compare_mode = st.radio("Chế độ so sánh:", ["Theo Domain tự động", "Tùy chọn 2 Văn bản cụ thể"], horizontal=True)

    if compare_mode == "Tùy chọn 2 Văn bản cụ thể":
        doc_a = st.selectbox("Văn bản A (Quy định Nội bộ):", ["100/QĐ-NHNO-AT", "250/QĐ-NHNO-QLRR", "315/QC-NHNO-TD", "410/QĐ-NHNO-TTNH", "600/QC-NHNO-CNTT"])
        doc_b = st.selectbox("Văn bản B (Đối ứng NHNN):", ["01/2014/TT-NHNN", "41/2016/TT-NHNN", "17/2023/QH15", "56/2024/TT-NHNN"])
    else:
        doc_a, doc_b = None, None

    if st.button("🚀 Phát Hiện Xung Đột & Mâu Thuẫn", type="primary", use_container_width=True):
        with st.spinner("Đang thực hiện Cross-Comparison qua BM25/Hybrid Retrieval & Gemini LLM..."):
            if compare_mode == "Tùy chọn 2 Văn bản cụ thể":
                res = comp_engine.check_compliance_conflict(doc_a, "Điều", doc_b, "Điều", domain_selected)
                conflict_list = [res]
            else:
                # Run sample suite for selected domain or preset pairs
                pair_map = {
                    "An toàn kho quỹ & Tiền mặt": ("100/QĐ-NHNO-AT", "01/2014/TT-NHNN"),
                    "CAR & Quản lý rủi ro": ("250/QĐ-NHNO-QLRR", "41/2016/TT-NHNN"),
                    "Tín dụng & Phê duyệt": ("315/QC-NHNO-TD", "17/2023/QH15"),
                    "Ngoại tệ & Kinh doanh ngoại hối": ("410/QĐ-NHNO-TTNH", "105/2016/TT-BTC"),
                    "Mạng lưới & Chi nhánh": ("520/QC-NHNO-MANGLUOI", "56/2024/TT-NHNN"),
                    "CNTT, An toàn thông tin & AI": ("600/QC-NHNO-CNTT", "01/2025/TT-NHNN")
                }
                skh1, skh2 = pair_map.get(domain_selected, ("100/QĐ-NHNO-AT", "01/2014/TT-NHNN"))
                res = comp_engine.check_compliance_conflict(skh1, "Điều", skh2, "Điều", domain_selected)
                conflict_list = [res]

            st.session_state["uc3_results"] = conflict_list
            st.success(f"Hoàn thành đối chiếu! Đã phân tích {len(conflict_list)} cặp quy định.")

    if "uc3_results" in st.session_state and st.session_state["uc3_results"]:
        st.markdown("### 📋 Kết Quả Phân Tích Mâu Thuẫn")
        
        for item in st.session_state["uc3_results"]:
            severity = item.get("severity", "NONE").upper()
            badge_class = "badge-high" if severity == "HIGH" else ("badge-medium" if severity == "MEDIUM" else "badge-low")
            
            with st.container():
                st.markdown(f"""
                <div class="conflict-card">
                    <h4>Mã Bản Ghi: <code>{item.get('conflict_id')}</code> | Domain: <b>{item.get('domain')}</b></h4>
                    <p><b>Trạng thái phân loại:</b> <span class="badge-review">{item.get('classification')}</span> | 
                       <b>Loại xung đột:</b> <code>{item.get('conflict_type')}</code> | 
                       <b>Mức độ Severity:</b> <span class="{badge_class}">{severity}</span> | 
                       <b>Cờ kiểm soát:</b> <code>NEEDS_HUMAN_REVIEW</code></p>
                </div>
                """, unsafe_allow_html=True)
                
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown("**Văn bản A (Quy định Nội bộ):**")
                    st.markdown(f'<div class="citation-box">{item.get("citation_a")}</div>', unsafe_allow_html=True)
                    st.caption(f"Trích đoạn: {item.get('text_a', '')}")
                with col_b:
                    st.markdown("**Văn bản B (NHNN / Văn bản đối ứng):**")
                    st.markdown(f'<div class="citation-box">{item.get("citation_b")}</div>', unsafe_allow_html=True)
                    st.caption(f"Trích đoạn: {item.get('text_b', '')}")

                st.info(f"💡 **Phân tích lý do từ AI:** {item.get('reason')}")
                st.markdown("---")

        # Download Report Buttons
        col_dl1, col_dl2 = st.columns(2)
        with col_dl1:
            csv_path = os.path.join("outputs", "compliance_conflicts.csv")
            if os.path.exists(csv_path):
                with open(csv_path, "rb") as f:
                    st.download_button("📥 Tải Báo cáo Compliance (CSV)", data=f, file_name="compliance_conflicts.csv", mime="text/csv")
        with col_dl2:
            md_path = os.path.join("outputs", "compliance_conflict_report.md")
            if os.path.exists(md_path):
                with open(md_path, "rb") as f:
                    st.download_button("📥 Tải Báo cáo Compliance (Markdown)", data=f, file_name="compliance_conflict_report.md", mime="text/markdown")

# ==========================================
# TAB 2: UC4 — AI Audit Checklist Generator
# ==========================================
with tab2:
    st.subheader("📋 AI Audit Checklist Generator — Scoped Risk Checklist")
    st.markdown("Nhập phạm vi kiểm toán (Domain, Unit) để AI sinh bản nháp Checklist Kiểm toán Rủi ro có trích dẫn Citation chính xác.")

    col_u1, col_u2 = st.columns(2)
    with col_u1:
        domain_input = st.selectbox(
            "Chọn Miền Kiểm toán (Domain):",
            options=[
                "An toàn Kho quỹ & Vận chuyển",
                "Bảo mật CNTT & AI",
                "Phán quyết Tín dụng",
                "CAR & Quản lý rủi ro",
                "Phân loại Nợ & Xử lý nợ xấu",
                "Ngoại tệ & Kinh doanh ngoại hối"
            ],
            key="tab2_domain"
        )
    with col_u2:
        unit_input = st.selectbox(
            "Chọn Đơn vị Được Kiểm toán (Unit Scope):",
            options=[
                "Chi nhánh loại I / Phòng Giao dịch",
                "Khối CNTT & Trung tâm Dữ liệu",
                "Phòng Kế toán & Kho quỹ",
                "Hội đồng Rủi ro & ALCO",
                "Phòng Quản lý Nợ & Xử lý Nợ xấu"
            ],
            key="tab2_unit"
        )

    if st.button("⚡ Tạo Bản Nháp Checklist Kiểm Toán", type="primary", use_container_width=True):
        with st.spinner(f"Đang sinh Checklist Kiểm toán cho Domain '{domain_input}' tại '{unit_input}' theo quyền {user_role}..."):
            items = audit_engine.generate_checklist(domain_input, unit_input, user_role=user_role)
            st.session_state["uc4_items"] = items
            st.success(f"Đã tạo thành công {len(items)} mục checklist kiểm toán rủi ro!")

    if "uc4_items" in st.session_state and st.session_state["uc4_items"]:
        items = st.session_state["uc4_items"]
        st.markdown("### 📝 Bản Nháp Checklist Kiểm Toán Rủi Ro")

        # Table Display
        df_display = pd.DataFrame(items)
        st.dataframe(
            df_display[["item_id", "domain", "unit_scope", "audit_question", "risk_level", "review_status"]],
            use_container_width=True
        )

        st.markdown("#### 🔎 Chi tiết từng Đầu mục & Citation Quy định Gốc:")
        for it in items:
            level = it.get("risk_level", "MEDIUM")
            badge_class = "badge-high" if level == "HIGH" else ("badge-medium" if level == "MEDIUM" else "badge-low")
            
            with st.expander(f"📌 [{it.get('item_id')}] {it.get('audit_question')[:80]}..."):
                st.markdown(f"**Câu hỏi kiểm toán:** {it.get('audit_question')}")
                st.markdown(f"**Rủi ro tiềm ẩn:** {it.get('risk_description')}")
                st.markdown(f"**Mức độ rủi ro:** <span class='{badge_class}'>{level}</span>", unsafe_allow_html=True)
                st.markdown(f"**Trích dẫn văn bản gốc (Citation):**")
                st.markdown(f'<div class="citation-box">{it.get("source_citation")}</div>', unsafe_allow_html=True)
                st.caption(f"Trạng thái xác minh: {it.get('review_status')}")

        # Download Buttons
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            csv_audit = os.path.join("outputs", "audit_checklist_results.csv")
            if os.path.exists(csv_audit):
                with open(csv_audit, "rb") as f:
                    st.download_button("📥 Tải Checklist Kiểm toán (CSV)", data=f, file_name="audit_checklist_results.csv", mime="text/csv")
        with col_c2:
            json_str = json.dumps(items, ensure_ascii=False, indent=2)
            st.download_button("📥 Tải Checklist Kiểm toán (JSON)", data=json_str.encode("utf-8"), file_name="audit_checklist.json", mime="application/json")

# ==========================================
# TAB 3: Audit Log & System Trail
# ==========================================
with tab3:
    st.subheader("📜 Audit Log & System Trail — Nhật Ký Hệ Thống")
    st.markdown("Theo dõi vết toàn bộ các truy xuất, kiểm tra mâu thuẫn và sinh checklist kiểm toán theo quy định quản trị RAG.")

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
        
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            role_filter = st.selectbox("Lọc theo Role:", options=["Tất cả"] + list(df_log["user_role"].unique()))
        with col_f2:
            action_filter = st.selectbox("Lọc theo Action:", options=["Tất cả"] + list(df_log["action"].unique()))

        filtered_log = df_log.copy()
        if role_filter != "Tất cả":
            filtered_log = filtered_log[filtered_log["user_role"] == role_filter]
        if action_filter != "Tất cả":
            filtered_log = filtered_log[filtered_log["action"] == action_filter]

        st.markdown(f"**Tổng số bản ghi log:** {len(filtered_log)} / {len(df_log)}")
        st.dataframe(filtered_log, use_container_width=True)

        with st.expander("📄 Xem chi tiết bản ghi Log mới nhất (JSON format)"):
            st.json(log_records[-1])
    else:
        st.info("Chưa có bản ghi Audit Log nào được ghi nhận.")

st.markdown("---")
st.caption("© 2026 Agribank AI Governance & Compliance Team — Vibe Coding Suite Buổi 18.")
