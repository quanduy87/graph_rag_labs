import os
import json
import uuid
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional

class AuditLogger:
    """
    Audit Trail Logger for Buoi 17 RAG Governance.
    Logs structured event records in JSON Lines format (audit_log.jsonl).
    Safely captures user roles, access decisions, citations, and RBAC metrics.
    """
    def __init__(self, log_file: Optional[str] = None):
        if log_file is None:
            log_file = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'outputs', 'audit_log.jsonl'))
        self.log_file = log_file
        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)

    def log_retrieval(
        self,
        user_id_demo: str,
        user_role: str,
        action: str,
        query: str,
        retrieval_method: str,
        retrieved_document_ids: List[str],
        retrieved_chunk_ids: List[str],
        citation_ids: List[str],
        rbac_filtered_out_count: int,
        status: str,  # "SUCCESS", "DENIED", "ERROR"
        request_id: Optional[str] = None,
        additional_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Ghi log audit trail cho mot request tra cuu RAG.
        """
        if not request_id:
            request_id = f"req_{uuid.uuid4().hex[:12]}"

        timestamp_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        record = {
            "timestamp_utc": timestamp_utc,
            "request_id": request_id,
            "user_id_demo": user_id_demo,
            "user_role": user_role,
            "action": action,
            "query": query,
            "retrieval_method": retrieval_method,
            "retrieved_document_ids": retrieved_document_ids,
            "retrieved_chunk_ids": retrieved_chunk_ids,
            "citation_ids": citation_ids,
            "rbac_filtered_out_count": rbac_filtered_out_count,
            "status": status
        }

        if additional_info:
            record["additional_info"] = additional_info

        # Filter out any accidental secret keys just in case
        for k in list(record.keys()):
            if any(secret_kw in k.lower() for secret_kw in ["password", "key", "secret", "token"]):
                del record[k]

        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

        return record

if __name__ == "__main__":
    logger = AuditLogger()
    print(f"Audit logger initialized. Logging to: {logger.log_file}")
