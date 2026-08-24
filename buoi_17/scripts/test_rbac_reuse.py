import os
import sys
import pandas as pd

# Add buoi_16/src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'buoi_16', 'src')))

from secure_retriever import SecureRetriever
from config import validate_roles, SYSTEM_ROLES

def analyze_data(csv_path):
    df = pd.read_csv(csv_path, encoding='utf-8-sig')
    total_chunks = len(df)
    
    role_counts = {role: 0 for role in SYSTEM_ROLES}
    multi_role_chunks = 0
    restricted_chunks = 0
    parse_errors = 0
    
    for idx, roles_str in enumerate(df['allowed_roles']):
        if not isinstance(roles_str, str) or not roles_str.strip():
            parse_errors += 1
            continue
        roles = [r.strip() for r in roles_str.split(',') if r.strip()]
        for r in roles:
            if r in role_counts:
                role_counts[r] += 1
        if len(roles) > 1:
            multi_role_chunks += 1
        if len(roles) < len(SYSTEM_ROLES):
            restricted_chunks += 1
            
    return {
        "total_chunks": total_chunks,
        "role_counts": role_counts,
        "multi_role_chunks": multi_role_chunks,
        "restricted_chunks": restricted_chunks,
        "parse_errors": parse_errors
    }

def test_unknown_roles():
    test_cases = [
        (["UnknownRole"], ["Guest"]),
        (["Hacker", "Auditor"], ["Guest"]),
        (["Admin", "UnknownRole"], ["Admin"]),
        ([], ["Guest"]),
    ]
    results = []
    for input_roles, expected in test_cases:
        actual = validate_roles(input_roles)
        results.append((input_roles, actual, actual == expected))
    return results

def run_retrieval_tests(csv_path):
    retriever = SecureRetriever(csv_path=csv_path)
    query = "Quy định về bảo mật thông tin, an toàn hệ thống và tuyển dụng nhân sự"
    
    roles_to_test = ["Admin", "HR", "Risk_Manager", "Staff", "Guest"]
    retrieval_summary = {}
    
    for role in roles_to_test:
        res = retriever.retrieve(query=query, user_roles=[role], top_k=5, method="Hybrid + Rerank")
        
        # Verify that all returned chunks actually allow the user's role (or user is Admin)
        valid_access = True
        for chunk in res["results"]:
            allowed = [r.strip() for r in str(chunk.get("allowed_roles", "")).split(",")]
            if role != "Admin" and role not in allowed:
                valid_access = False
                break
                
        retrieval_summary[role] = {
            "total_authorized": res["total_authorized_chunks"],
            "filtered_out": res["filtered_out_count"],
            "retrieved_count": len(res["results"]),
            "valid_access": valid_access,
            "top_chunks": [
                {
                    "chunk_id": r.get("chunk_id"),
                    "title": r.get("title"),
                    "allowed_roles": r.get("allowed_roles"),
                    "score": r.get("score")
                } for r in res["results"]
            ]
        }
    return retrieval_summary

if __name__ == "__main__":
    csv_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'buoi_16', 'data', 'processed', 'chunks_secure.csv'))
    print("Analyzing data...")
    data_stats = analyze_data(csv_path)
    print("Data stats:", data_stats)
    
    print("\nTesting unknown roles...")
    unknown_results = test_unknown_roles()
    print("Unknown role validation results:", unknown_results)
    
    print("\nRunning retrieval tests across 5 roles...")
    retrieval_results = run_retrieval_tests(csv_path)
    for role, stats in retrieval_results.items():
        print(f"Role {role}: Authorized={stats['total_authorized']}, Filtered Out={stats['filtered_out']}, Retrieved={stats['retrieved_count']}, Valid Access={stats['valid_access']}")
