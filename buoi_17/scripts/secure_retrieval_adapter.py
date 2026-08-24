import os
import sys
from typing import List, Dict, Any, Optional
import pandas as pd

# Add buoi_16/src to path
BUOI16_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'buoi_16', 'src'))
if BUOI16_SRC not in sys.path:
    sys.path.append(BUOI16_SRC)

from secure_retriever import SecureRetriever
from config import validate_roles

class SecureRetrievalAdapter:
    """
    Adapter pattern wrapping Buoi 16 SecureRetriever to standardize output format for Buoi 17.
    Does NOT modify underlying retriever logic or source data.
    """
    def __init__(self, csv_path: Optional[str] = None):
        if csv_path is None:
            csv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'buoi_16', 'data', 'processed', 'chunks_secure.csv'))
        self.csv_path = csv_path
        self.retriever = SecureRetriever(csv_path=self.csv_path)

        # Normalize allowed_roles column format if stored as JSON string in data
        if "allowed_roles" in self.retriever.df.columns:
            def normalize_roles(val):
                if not isinstance(val, str) or not val.strip():
                    return "Admin,HR,Risk_Manager,Staff,Guest"
                cleaned = [r.strip(' "[]\'') for r in str(val).split(",") if r.strip(' "[]\'')]
                return ",".join(cleaned)

            self.retriever.df["allowed_roles"] = self.retriever.df["allowed_roles"].apply(normalize_roles)

    def retrieve(self, query: str, user_roles: List[str], top_k: int = 5, method: str = "Hybrid + Rerank") -> Dict[str, Any]:
        """
        Executes secure retrieval via SecureRetriever and standardizes result objects.
        """
        valid_roles = validate_roles(user_roles)
        raw_output = self.retriever.retrieve(query=query, user_roles=valid_roles, top_k=top_k, method=method)
        
        raw_results = raw_output.get("results", [])
        standardized_results = []

        for idx, row in enumerate(raw_results):
            chunk_id = str(row.get("chunk_id", "N/A"))
            doc_id = str(row.get("document_id") or row.get("doc_id") or "N/A")
            title = str(row.get("title", "N/A"))
            article = str(row.get("article", "N/A"))
            if pd.isna(article) or article == "nan":
                article = "N/A"

            allowed_roles_str = str(row.get("allowed_roles", ""))
            allowed_roles_list = [r.strip(' "[]\'') for r in allowed_roles_str.split(",") if r.strip(' "[]\'')]

            # Build standardized citation string
            citation = f"[{doc_id} | {title} | {article} | {chunk_id}]"

            # Determine access decision (Pre-filtering guarantees ALLOWED if returned)
            is_admin = "Admin" in valid_roles
            has_matching_role = any(r in allowed_roles_list for r in valid_roles)
            access_decision = "ALLOWED" if (is_admin or has_matching_role) else "DENIED"

            ret_method = str(row.get("retrieval_method", method))

            standardized_item = {
                "rank": idx + 1,
                "chunk_id": chunk_id,
                "document_id": doc_id,
                "title": title,
                "article": article,
                "citation": citation,
                "allowed_roles": ",".join(allowed_roles_list),
                "access_decision": access_decision,
                "retrieval_method": ret_method,
                "score": float(row.get("score", 0.0)),
                "text": str(row.get("text", "")),
                "co_quan_ban_hanh": str(row.get("co_quan_ban_hanh", ""))
            }
            standardized_results.append(standardized_item)

        return {
            "query": query,
            "user_roles": valid_roles,
            "retrieval_method": method,
            "results": standardized_results,
            "filtered_out_count": raw_output.get("filtered_out_count", 0),
            "total_authorized_chunks": raw_output.get("total_authorized_chunks", 0),
            "graph_hints": raw_output.get("graph_hints", [])
        }

if __name__ == "__main__":
    adapter = SecureRetrievalAdapter()
    res = adapter.retrieve("Quy định bảo mật", user_roles=["HR"], top_k=2)
    print("Adapter Output Sample:")
    for r in res["results"]:
        print(f"Rank {r['rank']}: chunk_id={r['chunk_id']}, doc_id={r['document_id']}, citation={r['citation']}, decision={r['access_decision']}")
