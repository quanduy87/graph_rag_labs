import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(BASE_DIR, "src"))

from secure_retriever import SecureRetriever

def main():
    print("==================================================")
    print("   DEMO TÌM KIẾM BẢO MẬT (SECURE RETRIEVAL DEMO)  ")
    print("==================================================")
    
    retriever = SecureRetriever()
    
    test_queries = [
        ("Mức lương tối thiểu ngạch bậc nhân sự", ["Guest"], "Role: Guest (Unauthorized)"),
        ("Mức lương tối thiểu ngạch bậc nhân sự", ["HR"], "Role: HR (Authorized)"),
        ("Hạn mức rủi ro tín dụng doanh nghiệp", ["Guest"], "Role: Guest (Unauthorized)"),
        ("Hạn mức rủi ro tín dụng doanh nghiệp", ["Risk_Manager"], "Role: Risk_Manager (Authorized)"),
        ("Thời gian làm việc tại các chi nhánh Agribank", ["Guest"], "Role: Guest (Public Content)")
    ]

    for q, roles, label in test_queries:
        print(f"\n--------------------------------------------------")
        print(f"[Query] '{q}' | {label}")
        output = retriever.retrieve(query=q, user_roles=roles, top_k=2, method="Hybrid + Rerank")
        
        print(f"[Stats] Authorized Candidates: {output['total_authorized_chunks']} | Filtered Out: {output['filtered_out_count']}")
        print(f"[Results Retrieved]: {len(output['results'])}")
        
        for idx, res in enumerate(output['results'], 1):
            chunk_id = res.get('chunk_id', 'N/A')
            allowed = res.get('allowed_roles', 'N/A')
            score = res.get('score', 0.0)
            text_snippet = str(res.get('text', ''))[:120].replace('\n', ' ')
            print(f"  {idx}. [{chunk_id}] (Score: {score:.4f}) | Allowed: [{allowed}]")
            print(f"     Text: {text_snippet}...")

    print("\n==================================================")
    print("   DEMO COMPLETED SUCCESSFULLY")
    print("==================================================")

if __name__ == "__main__":
    main()
