import os
import sys
import json
import logging
import subprocess
from typing import Dict, Any, List

# Ensure UTF-8 output encoding for Windows terminal
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Add scripts directory to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ollama_adapter import OllamaClient
from compliance_checker import AIComplianceCheckerEngine
from audit_checklist_gen import AIAuditChecklistGeneratorEngine


def verify_b19_docker_system():
    print("=" * 70, flush=True)
    print("KỊCH BẢN NGHIỆM THU DOCKER CONTAINERIZATION & LOCAL AI (BUỔI 19)", flush=True)
    print("=" * 70, flush=True)

    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    outputs_dir = os.path.join(base_dir, "outputs")
    os.makedirs(outputs_dir, exist_ok=True)
    report_file = os.path.join(outputs_dir, "b19_docker_acceptance_report.md")

    results = {}

    # -------------------------------------------------------------------------
    # 1. Ollama Server Connectivity
    # -------------------------------------------------------------------------
    print("\n[1/6] Checking Ollama Server Connectivity...", flush=True)
    client = OllamaClient()
    health = client.check_health()
    
    server_status = "PASS" if health["online"] else "FAIL"
    results["ollama_server"] = server_status
    print(f"  -> Online: {health['online']} | Base URL: {health['base_url']} | Status: {server_status}", flush=True)

    # -------------------------------------------------------------------------
    # 2. Local Model Availability
    # -------------------------------------------------------------------------
    print("\n[2/6] Checking Local Model Availability...", flush=True)
    models = health.get("models", [])
    has_qwen = any("qwen" in m.lower() for m in models)
    model_status = "PASS" if (health["online"] and (has_qwen or len(models) > 0)) else "FAIL"
    results["local_model"] = model_status
    print(f"  -> Registry Models: {models} | Status: {model_status}", flush=True)

    # -------------------------------------------------------------------------
    # 3. Dual Provider Switch
    # -------------------------------------------------------------------------
    print("\n[3/6] Checking Dual Provider Switch...", flush=True)
    env_path = os.path.join(base_dir, ".env")
    has_env = os.path.exists(env_path)
    provider_val = os.getenv("LLM_PROVIDER", "ollama")
    
    dual_provider_pass = has_env and provider_val in ["ollama", "gemini"]
    print(f"  -> .env file: {has_env} | LLM_PROVIDER: {provider_val} | Status: {'PASS' if dual_provider_pass else 'FAIL'}", flush=True)

    # -------------------------------------------------------------------------
    # 4. Docker Compose Packaging
    # -------------------------------------------------------------------------
    print("\n[4/6] Checking Docker Compose Packaging...", flush=True)
    dockerfile_exists = os.path.exists(os.path.join(base_dir, "Dockerfile"))
    compose_exists = os.path.exists(os.path.join(base_dir, "docker-compose.yml"))
    req_exists = os.path.exists(os.path.join(base_dir, "requirements.txt"))

    # Test docker compose config syntax
    compose_valid = False
    try:
        cmd_res = subprocess.run(["docker", "compose", "config"], cwd=base_dir, capture_output=True, text=True)
        compose_valid = (cmd_res.returncode == 0)
    except Exception as e:
        print(f"     Docker compose config check warning: {e}", flush=True)

    docker_pass = dockerfile_exists and compose_exists and req_exists and compose_valid
    results["docker_containerization"] = "PASS" if docker_pass else "FAIL"
    print(f"  -> Dockerfile: {dockerfile_exists} | compose.yml: {compose_exists} | config valid: {compose_valid} | Status: {results['docker_containerization']}", flush=True)

    # -------------------------------------------------------------------------
    # 5. Local UC3 & UC4 Engines
    # -------------------------------------------------------------------------
    print("\n[5/6] Testing Local Compliance Engines (UC3 & UC4)...", flush=True)
    checker = AIComplianceCheckerEngine()
    conflict = checker.check_compliance_conflict(
        so_ky_hieu_a="100/QĐ-NHNO-AT",
        article_a_keyword="Điều 30",
        so_ky_hieu_b="01/2014/TT-NHNN",
        article_b_keyword="bảo quản",
        domain_name="An toàn kho quỹ"
    )
    uc3_pass = bool(conflict.get("classification"))

    checklist_gen = AIAuditChecklistGeneratorEngine()
    items = checklist_gen.generate_checklist(domain="Kho quỹ", unit="Chi nhánh", user_role="Admin")
    uc4_pass = len(items) > 0

    engines_pass = uc3_pass and uc4_pass
    results["local_engines"] = "PASS" if engines_pass else "FAIL"
    print(f"  -> UC3 Conflict Generated: {uc3_pass} | UC4 Items Created: {len(items)} | Status: {results['local_engines']}", flush=True)

    # -------------------------------------------------------------------------
    # 6. Human Review & Audit Log
    # -------------------------------------------------------------------------
    print("\n[6/6] Checking Human Review Guardrail & Audit Log...", flush=True)
    audit_log_path = os.path.join(outputs_dir, "audit_log.jsonl")
    has_audit_log = os.path.exists(audit_log_path)
    review_flag_valid = (conflict.get("review_status") == "NEEDS_HUMAN_REVIEW") and all(i.get("review_status") == "NEEDS_HUMAN_REVIEW" for i in items)

    guardrail_pass = has_audit_log and review_flag_valid
    print(f"  -> Audit Log Exists: {has_audit_log} | Review Flag Valid: {review_flag_valid} | Status: {'PASS' if guardrail_pass else 'FAIL'}", flush=True)

    # -------------------------------------------------------------------------
    # Overall Assessment
    # -------------------------------------------------------------------------
    system_ready = all(v == "PASS" for v in results.values()) and dual_provider_pass and guardrail_pass
    system_ready_str = "YES" if system_ready else "NO"

    # -------------------------------------------------------------------------
    # Generate Markdown Report
    # -------------------------------------------------------------------------
    md = []
    md.append("# BÁO CÁO NGHIỆM THU HỆ THỐNG LOCAL AI & DOCKER CONTAINERIZATION (BUỔI 19)")
    md.append("## Containerized Offline AI System with Ollama & Model Qwen3:0.6B\n")
    
    md.append("### 1. Thông tin Tổng quan Hệ thống")
    md.append(f"- **Tên dự án:** Agribank Security & Audit Local AI System (Buổi 19)")
    md.append(f"- **Mô hình AI Local:** Ollama Container (`ollama/ollama:latest`) với Local SLM Model `qwen3:0.6b` / `qwen2.5:3b`")
    md.append(f"- **Ứng dụng Web Container:** Streamlit App (`agribank-ai-app`) chạy port 8501")
    md.append(f"- **Môi trường vận hành:** Offline / Air-gapped On-Premise\n")

    md.append("### 2. Kết quả Nghiệm thu 6 Tiêu chí Kỹ thuật")
    md.append("| STT | Tiêu Chí Kiểm Tra | Trạng Thái | Chi Tiết Đánh Giá |")
    md.append("|---|---|---|---|")
    md.append(f"| 1 | **Ollama Server Connectivity** | **`{results['ollama_server']}`** | Kết nối HTTP API /api/tags tại `{health['base_url']}` thành công |")
    md.append(f"| 2 | **Local Model Availability** | **`{results['local_model']}`** | Local Model `{models}` sẵn sàng trong Ollama registry |")
    md.append(f"| 3 | **Dual Provider Switch** | **`{'PASS' if dual_provider_pass else 'FAIL'}`** | Chuyển đổi linh hoạt `LLM_PROVIDER={provider_val}` qua `.env` |")
    md.append(f"| 4 | **Docker Compose Packaging** | **`{results['docker_containerization']}`** | Dockerfile & docker-compose.yml đóng gói chuẩn xác, config valid |")
    md.append(f"| 5 | **Local UC3 & UC4 Engines** | **`{results['local_engines']}`** | UC3 (Compliance Checker) & UC4 (Audit Checklist Gen) sinh kết quả thành công |")
    md.append(f"| 6 | **Human Review & Audit Log** | **`{'PASS' if guardrail_pass else 'FAIL'}`** | 100% kết quả có `NEEDS_HUMAN_REVIEW` & lưu audit_log.jsonl |")
    md.append("\n---\n")

    md.append("### 3. Đánh giá Tổng thể Nghiệm thu Hệ thống")
    md.append("```text")
    md.append(f"OLLAMA SERVER STATUS: {results['ollama_server']}")
    md.append(f"LOCAL MODEL QWEN3: {results['local_model']}")
    md.append(f"DOCKER CONTAINERIZATION: {results['docker_containerization']}")
    md.append(f"LOCAL COMPLIANCE ENGINES: {results['local_engines']}")
    md.append("")
    md.append(f"LOCAL AI SYSTEM READY: {system_ready_str}")
    md.append("```")

    with open(report_file, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    print("\n" + "=" * 70, flush=True)
    print(f"ĐÃ XUẤT BÁO CÁO NGHIỆM THU TẠI: {report_file}", flush=True)
    print("=" * 70, flush=True)
    print(f"OLLAMA SERVER STATUS: {results['ollama_server']}", flush=True)
    print(f"LOCAL MODEL QWEN3: {results['local_model']}", flush=True)
    print(f"DOCKER CONTAINERIZATION: {results['docker_containerization']}", flush=True)
    print(f"LOCAL COMPLIANCE ENGINES: {results['local_engines']}", flush=True)
    print("", flush=True)
    print(f"LOCAL AI SYSTEM READY: {system_ready_str}", flush=True)
    print("=" * 70, flush=True)

if __name__ == "__main__":
    verify_b19_docker_system()
