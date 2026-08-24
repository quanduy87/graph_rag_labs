import os
import sys
import argparse
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')

buoi14_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if buoi14_dir not in sys.path:
    sys.path.insert(0, buoi14_dir)

from src.bm25_retriever import BM25Retriever
from src.dense_retriever import DenseRetriever
from src.hybrid_retriever import HybridRetriever
from src.reranker import CrossEncoderReranker

def get_graph_hints(doc_ids):
    candidates = [
        os.path.abspath(os.path.join(buoi14_dir, "..", "buoi 10", "kb+hops", "relationships.csv")),
        os.path.abspath(os.path.join(buoi14_dir, "..", "kb+hops", "relationships.csv")),
    ]
    rel_df = pd.DataFrame()
    for c in candidates:
        if os.path.exists(c):
            rel_df = pd.read_csv(c, encoding='utf-8-sig')
            break
            
    hints = []
    if rel_df.empty:
        return hints
        
    for doc_id in doc_ids:
        doc_id_str = str(doc_id)
        matches = rel_df[
            (rel_df['doc_id'].astype(str) == doc_id_str) | 
            (rel_df['other_doc_id'].astype(str) == doc_id_str)
        ]
        for _, r in matches.iterrows():
            hints.append({
                "source_doc": str(r['doc_id']),
                "target_doc": str(r['other_doc_id']),
                "relation": r.get('relationship', r.get('relationship_type', 'LIEN_QUAN'))
            })
    return hints

def retrieve(question: str, method: str = "hybrid_rerank", top_k: int = 5):
    method = method.lower().strip()
    
    if method == "bm25":
        retriever = BM25Retriever()
        df_res = retriever.retrieve(question, top_k=top_k)
    elif method == "dense":
        retriever = DenseRetriever()
        df_res = retriever.retrieve(question, top_k=top_k)
    elif method == "hybrid":
        retriever = HybridRetriever()
        df_res = retriever.retrieve(question, top_k=top_k)
    elif method in ["hybrid_rerank", "hybrid+rerank"]:
        retriever = HybridRetriever()
        reranker = CrossEncoderReranker()
        cand_df = retriever.retrieve(question, top_k=max(top_k * 3, 15))
        df_res = reranker.rerank(question, cand_df, top_k=top_k)
        df_res['retrieval_method'] = 'Hybrid + Rerank'
    else:
        raise ValueError(f"Unknown method: {method}")
        
    return df_res

def main():
    parser = argparse.ArgumentParser(description="Unified RAG Retrieval CLI Demo")
    parser.add_argument("--query", type=str, default="Thủ tục cấp Giấy phép quỹ tín dụng nhân dân", help="Query string")
    parser.add_argument("--method", type=str, default="hybrid_rerank", choices=["bm25", "dense", "hybrid", "hybrid_rerank"], help="Retrieval method")
    parser.add_argument("--top-k", type=int, default=5, help="Top k results")
    args = parser.parse_args()

    print(f"[*] Executing unified retrieval for query: '{args.query}'")
    print(f"[*] Method: '{args.method}' | Top-k: {args.top_k}")
    
    df_res = retrieve(args.query, method=args.method, top_k=args.top_k)
    
    print("\n" + "="*80)
    print(f"                     RETRIEVAL RESULTS ({args.method.upper()})                     ")
    print("="*80)
    
    doc_ids_retrieved = []
    
    for idx, row in df_res.iterrows():
        rank = row.get('rank', idx + 1)
        cid = row['chunk_id']
        doc_id = str(row['document_id'])
        doc_ids_retrieved.append(doc_id)
        score = row.get('rerank_score', row.get('score', row.get('retrieval_score', 0.0)))
        citation = row['citation']
        text = str(row['text'])
        
        print(f"Rank {rank} | Chunk: {cid} | Doc: {doc_id} | Score: {score:.6f}")
        print(f"Citation: {citation}")
        print(f"Text    : {text[:130]}...\n" + "-"*80)

    print("\n" + "="*80)
    print("                                GRAPH HINTS                                ")
    print("="*80)
    hints = get_graph_hints(doc_ids_retrieved)
    if hints:
        for h in hints:
            print(f"  [Link] Doc {h['source_doc']} ---> ({h['relation']}) ---> Doc {h['target_doc']}")
    else:
        print("  No direct relationships found for retrieved documents in relationships.csv.")
    print("="*80)

if __name__ == "__main__":
    main()
