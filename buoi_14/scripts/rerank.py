import os
import sys
import argparse
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')

buoi14_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if buoi14_dir not in sys.path:
    sys.path.insert(0, buoi14_dir)

from src.hybrid_retriever import HybridRetriever
from src.reranker import CrossEncoderReranker

def main():
    parser = argparse.ArgumentParser(description="Hybrid + Reranking Search CLI")
    parser.add_argument("--query", type=str, default="Ai có thẩm quyền phê duyệt giao dịch và kiểm tra kho tiền?", help="Query text")
    parser.add_argument("--candidate-k", type=int, default=20, help="Candidate k for Hybrid Retrieval")
    parser.add_argument("--top-k", type=int, default=5, help="Top k reranked output results")
    args = parser.parse_args()

    print(f"[*] Query: '{args.query}'")
    print(f"[*] Candidate-k: {args.candidate_k} | Top-k: {args.top_k}")
    
    hybrid = HybridRetriever()
    reranker = CrossEncoderReranker()
    
    # Step 1: Hybrid candidate retrieval
    hybrid_candidates = hybrid.retrieve(args.query, top_k=args.candidate_k, candidate_k=args.candidate_k)
    before_rerank = hybrid_candidates.head(args.top_k).copy().reset_index(drop=True)
    before_rerank['rank'] = range(1, len(before_rerank) + 1)
    
    # Step 2: Rerank candidates
    after_rerank = reranker.rerank(args.query, hybrid_candidates, top_k=args.top_k)
    
    print("\n" + "="*80)
    print("                              BEFORE RERANK (Hybrid RRF)                              ")
    print("="*80)
    for idx, row in before_rerank.iterrows():
        print(f"Rank {row['rank']} | Chunk: {row['chunk_id']} | Doc: {row['document_id']} | RRF Score: {row['rrf_score']:.6f}")
        print(f"Citation: {row['citation']}")
        print(f"Text    : {row['text'][:120]}...\n" + "-"*80)

    print("\n" + "="*80)
    print("                              AFTER RERANK (Re-ordered)                              ")
    print("="*80)
    for idx, row in after_rerank.iterrows():
        print(f"Rank {row['final_rank']} | Chunk: {row['chunk_id']} | Doc: {row['document_id']} | Rerank Score: {row['rerank_score']:.6f}")
        print(f"Citation: {row['citation']}")
        print(f"Text    : {row['text'][:120]}...\n" + "-"*80)

if __name__ == "__main__":
    main()
