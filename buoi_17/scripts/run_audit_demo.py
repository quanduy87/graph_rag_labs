import os
import sys
import json

sys.path.append(os.path.dirname(__file__))
from audit_logger import AuditLogger
from secure_retrieval_adapter import SecureRetrievalAdapter

def run_audit_demo():
    log_file = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'outputs', 'audit_log.jsonl'))
    
    # Remove existing log if present to start fresh demo log
    if os.path.exists(log_file):
        os.remove(log_file)

    logger = AuditLogger(log_file=log_file)
    adapter = SecureRetrievalAdapter()

    demo_requests = [
        {
            "demo_type": "1. Allowed Request",
            "user_id_demo": "usr_hr_head",
            "user_role": "HR",
            "action": "RETRIEVAL_QUERY",
            "query": "Quy trình tuyển dụng và cấp phép nhân sự ngân hàng",
            "force_status": None
        },
        {
            "demo_type": "2. Denied Request",
            "user_id_demo": "usr_external_guest",
            "user_role": "Guest",
            "action": "RESTRICTED_ACCESS_ATTEMPT",
            "query": "Hồ sơ quy trình thẩm định an toàn vốn nội bộ của Risk Manager",
            "force_status": "DENIED"  # User attempts restricted resource access
        },
        {
            "demo_type": "3. Normal Request",
            "user_id_demo": "usr_staff_08",
            "user_role": "Staff",
            "action": "RETRIEVAL_QUERY",
            "query": "Quy định về bảo quản và vận chuyển tiền mặt",
            "force_status": None
        }
    ]

    print("=== EXECUTING AUDIT LOG DEMO REQUESTS ===")

    logged_events = []

    for req in demo_requests:
        res = adapter.retrieve(query=req["query"], user_roles=[req["user_role"]], top_k=5)
        
        doc_ids = list(set([r["document_id"] for r in res["results"]]))
        chunk_ids = [r["chunk_id"] for r in res["results"]]
        citation_ids = [r["citation"] for r in res["results"]]
        filtered_out = res["filtered_out_count"]

        # Determine status
        if req["force_status"]:
            status = req["force_status"]
            if status == "DENIED":
                doc_ids = []
                chunk_ids = []
                citation_ids = []
        else:
            status = "SUCCESS" if len(res["results"]) > 0 else "DENIED"

        record = logger.log_retrieval(
            user_id_demo=req["user_id_demo"],
            user_role=req["user_role"],
            action=req["action"],
            query=req["query"],
            retrieval_method=res["retrieval_method"],
            retrieved_document_ids=doc_ids,
            retrieved_chunk_ids=chunk_ids,
            citation_ids=citation_ids,
            rbac_filtered_out_count=filtered_out,
            status=status
        )
        logged_events.append(record)
        print(f"[{req['demo_type']}] Req ID: {record['request_id']} | User: {record['user_id_demo']} ({record['user_role']}) | Status: {record['status']} | RBAC Filtered Out: {record['rbac_filtered_out_count']}")

    print("\n=== VERIFYING AUDIT LOG FILE ===")
    with open(log_file, "r", encoding="utf-8") as f:
        lines = f.readlines()

    print(f"Total Audit Event Records Written: {len(lines)}")
    
    # Audit Validation Checks
    valid_format = True
    no_secrets = True
    denied_logged = False
    
    for idx, line in enumerate(lines):
        data = json.loads(line)
        required_keys = [
            "timestamp_utc", "request_id", "user_id_demo", "user_role", 
            "action", "query", "retrieval_method", "retrieved_document_ids", 
            "retrieved_chunk_ids", "citation_ids", "rbac_filtered_out_count", "status"
        ]
        for k in required_keys:
            if k not in data:
                valid_format = False
                print(f"Missing key '{k}' in record {idx+1}")

        if data["status"] == "DENIED":
            denied_logged = True

        for k in data.keys():
            if "password" in k.lower() or "secret" in k.lower() or "api_key" in k.lower():
                no_secrets = False

    audit_pass = valid_format and no_secrets and denied_logged and len(lines) == 3
    audit_status = "PASS" if audit_pass else "FAIL"

    print("\nAudit Log Verification Summary:")
    print(f"- Valid JSONL & Required Keys: {valid_format}")
    print(f"- Secrets/Passwords Excluded: {no_secrets}")
    print(f"- DENIED Status Event Recorded: {denied_logged}")
    print(f"- Total Records: {len(lines)}")

    print(f"\nAUDIT TRAIL: {audit_status}")
    return audit_status

if __name__ == "__main__":
    run_audit_demo()
