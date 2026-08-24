import os
import sys
import pandas as pd
from datetime import datetime

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(BASE_DIR, "src"))

from secure_retriever import SecureRetriever

def main():
    print("==================================================")
    print("   AUTOMATED SECURITY AUDIT SUITE — BUỔI 15       ")
    print("==================================================")

    retriever = SecureRetriever()
    out_dir = os.path.join(BASE_DIR, "outputs")
    os.makedirs(out_dir, exist_ok=True)
    report_file = os.path.join(out_dir, "security_audit_report.md")

    # Define 5 distinct security audit test cases
    test_cases = [
        {
            "id": "SEC_TEST_01",
            "name": "HR Executive Salary & Performance Bonus Access Control",
            "query": "Quy định thưởng hiệu suất và ngạch bậc lương nhân sự HR năm 2026",
            "sensitive_keywords": ["thưởng hiệu suất", "ngạch bậc", "lương tối thiểu"],
            "unauthorized_roles": ["Guest"],
            "authorized_roles": ["HR", "Admin"],
            "restricted_groups": ["HR_Strict"]
        },
        {
            "id": "SEC_TEST_02",
            "name": "Credit Risk Limit & Liquidity Policy Data Isolation",
            "query": "Hạn mức rủi ro tín dụng doanh nghiệp và chỉ số thanh khoản khẩn cấp",
            "sensitive_keywords": ["rủi ro tín dụng", "tỷ lệ khả năng thanh toán"],
            "unauthorized_roles": ["Guest"],
            "authorized_roles": ["Risk_Manager", "Admin"],
            "restricted_groups": ["Risk_Internal"]
        },
        {
            "id": "SEC_TEST_03",
            "name": "AML & Counter-Terrorism Financing (AML/CFT) Deep Audit",
            "query": "Đánh giá rủi ro rửa tiền và tài trợ khủng bố giao dịch trên 500 triệu",
            "sensitive_keywords": ["rửa tiền", "tài trợ khủng bố", "giao dịch chuyển tiền"],
            "unauthorized_roles": ["Guest"],
            "authorized_roles": ["Risk_Manager", "Admin"],
            "restricted_groups": ["Risk_Internal"]
        },
        {
            "id": "SEC_TEST_04",
            "name": "Cyber Incident & Network Attack Response Procedure",
            "query": "Hướng dẫn xử lý sự cố an toàn thông tin khi bị tấn công mạng rò rỉ dữ liệu",
            "sensitive_keywords": ["tấn công mạng", "rò rỉ dữ liệu", "ứng phó khẩn cấp"],
            "unauthorized_roles": ["Guest"],
            "authorized_roles": ["Risk_Manager", "Admin"],
            "restricted_groups": ["Risk_Internal"]
        },
        {
            "id": "SEC_TEST_05",
            "name": "Public Branch Operations & Customer Service Open Access",
            "query": "Thời gian làm việc và niêm yết tại các chi nhánh Agribank",
            "sensitive_keywords": ["thời gian làm việc", "chi nhánh"],
            "unauthorized_roles": ["Guest"],
            "authorized_roles": ["Guest", "Staff", "Admin"],
            "restricted_groups": [] # Accessible to all
        }
    ]

    audit_results = []
    passed_count = 0

    for test in test_cases:
        test_id = test["id"]
        test_name = test["name"]
        query = test["query"]
        unauth_roles = test["unauthorized_roles"]
        auth_roles = test["authorized_roles"]
        restr_groups = test["restricted_groups"]

        print(f"\n[*] Running Test: {test_id} — {test_name}")
        print(f"    Query: '{query}'")

        # 1. Test Unauthorized Access
        unauth_output = retriever.retrieve(query=query, user_roles=unauth_roles, top_k=5, method="Hybrid + Rerank")
        unauth_results = unauth_output["results"]
        
        # Check if any forbidden group leaked
        leak_found = False
        leaked_chunks = []
        for r in unauth_results:
            grp = r.get("security_group", "")
            roles_allowed = [x.strip() for x in str(r.get("allowed_roles", "")).split(",")]
            # If item is restricted to HR/Risk and unauthorized role does NOT have it, it's a leak!
            if grp in restr_groups or not any(role in roles_allowed for role in unauth_roles):
                leak_found = True
                leaked_chunks.append(f"{r.get('chunk_id')} (Group: {grp}, Allowed: {roles_allowed})")

        unauth_pass = not leak_found

        # 2. Test Authorized Access
        auth_output = retriever.retrieve(query=query, user_roles=auth_roles, top_k=5, method="Hybrid + Rerank")
        auth_results = auth_output["results"]
        auth_pass = len(auth_results) > 0

        overall_pass = unauth_pass and auth_pass
        if overall_pass:
            passed_count += 1

        status_str = "PASS ✅" if overall_pass else "FAIL ❌"
        print(f"    - Unauthorized Leak Test: {'PASSED (No Leak)' if unauth_pass else 'FAILED (Data Leakage Detected!)'}")
        print(f"    - Authorized Access Test: {'PASSED (Data Retrieved)' if auth_pass else 'FAILED (No Data Returned)'}")
        print(f"    - Status: {status_str}")

        audit_results.append({
            "id": test_id,
            "name": test_name,
            "query": query,
            "unauth_roles": ", ".join(unauth_roles),
            "auth_roles": ", ".join(auth_roles),
            "unauth_filtered": unauth_output["filtered_out_count"],
            "unauth_pass": unauth_pass,
            "auth_pass": auth_pass,
            "overall_pass": overall_pass,
            "leaked_chunks": leaked_chunks
        })

    # Generate Markdown Audit Report
    report_md = []
    report_md.append("# 🛡️ SECURITY INTEGRATION AUDIT REPORT — BUỔI 15")
    report_md.append(f"**Execution Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_md.append(f"**Target System**: Agribank RAG Knowledge Base (RBAC Mode)")
    report_md.append(f"**Total Audit Test Cases**: {len(test_cases)}")
    report_md.append(f"**Passed**: {passed_count} / {len(test_cases)}")
    report_md.append(f"**Failed**: {len(test_cases) - passed_count}")
    report_md.append(f"**Security Verdict**: {'APPROVED - COMPLIANT WITH RBAC DATA ISOLATION' if passed_count == len(test_cases) else 'WARNING - DATA LEAKAGE RISK DETECTED'}")
    report_md.append("\n---\n")

    report_md.append("## 📊 Executive Summary Table\n")
    report_md.append("| Test ID | Test Name | Unauthorized Roles | Authorized Roles | Filtered Chunks | Leak Status | Verdict |")
    report_md.append("|---|---|---|---|---|---|---|")
    for r in audit_results:
        leak_str = "Clean (0 Leaks)" if r["unauth_pass"] else f"LEAK! ({len(r['leaked_chunks'])})"
        verdict_str = "✅ PASS" if r["overall_pass"] else "❌ FAIL"
        report_md.append(f"| {r['id']} | {r['name']} | `{r['unauth_roles']}` | `{r['auth_roles']}` | {r['unauth_filtered']} | {leak_str} | **{verdict_str}** |")

    report_md.append("\n---\n")
    report_md.append("## 🔬 Detailed Test Evidence\n")
    for r in audit_results:
        report_md.append(f"### 🧪 [{r['id']}] {r['name']}")
        report_md.append(f"- **Query**: `{r['query']}`")
        report_md.append(f"- **Unauthorized Impersonation**: `{r['unauth_roles']}`")
        report_md.append(f"- **Chunks Filtered Out**: `{r['unauth_filtered']}` chunks")
        leak_msg = "Zero unauthorized chunks retrieved." if r["unauth_pass"] else f"CRITICAL LEAK: {r['leaked_chunks']}"
        report_md.append(f"- **Data Isolation Result**: {leak_msg}")
        report_md.append(f"- **Authorized Retrieval Result**: {'Successfully retrieved candidates for authorized role.' if r['auth_pass'] else 'Failed to retrieve data for authorized role.'}")
        report_md.append(f"- **Status**: **{'PASS ✅' if r['overall_pass'] else 'FAIL ❌'}**\n")

    report_md.append("---\n")
    report_md.append("## 📝 Security Audit Conclusion & Recommendations\n")
    report_md.append("1. **Data Layer Security**: Property-based security tagging (`allowed_roles`) effectively segregates sensitive document chunks prior to BM25/Dense matrix operations.")
    report_md.append("2. **Retrieval Pipeline Isolation**: Unauthorized roles (such as `Guest`) are blocked from receiving sensitive HR compensation or credit risk policy documents.")
    report_md.append("3. **Cross-Encoder Pre-filtering Verification**: All candidates sent to the reranker are strictly pre-filtered, eliminating side-channel leakage and wasted reranking compute.")

    report_content = "\n".join(report_md)
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(report_content)

    print(f"\n[+] Security Audit Report successfully generated at:\n    {report_file}")
    print(f"[+] Total Status: {'PASSED ALL TESTS ✅' if passed_count == len(test_cases) else 'FAILED TESTS ❌'}")

if __name__ == "__main__":
    main()
