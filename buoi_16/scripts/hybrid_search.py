import os
import sys
import argparse
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')

buoi14_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if buoi14_dir not in sys.path:
    sys.path.insert(0, buoi14_dir)

from src.hybrid_retriever import HybridRetriever

def main():
    parser = argparse.ArgumentParser(description="Hybrid Search (RRF) CLI")
    parser.add_argument("--query", type=str, default="Quy định về bảo quản và vận chuyển tiền mặt trong ngân hàng", help="Query string")
    parser.add_argument("--candidate-k", type=int, default=20, help="Candidate K per retriever")
    parser.add_argument("--top-k", type=int, default=5, help="Top K output results")
    args = parser.parse_args()

    print(f"[*] Hybrid Search for query: '{args.query}'")
    print(f"[*] Candidate-k: {args.candidate_k} | Top-k: {args.top_k}")
    
    hybrid = HybridRetriever()
    res_df = hybrid.retrieve(args.query, top_k=args.top_k, candidate_k=args.candidate_k)
    
    print("\n" + "="*85)
    print("                                HYBRID RESULTS                                ")
    print("="*85)
    print(f"{'Rank':<6} | {'Chunk ID':<16} | {'BM25 Rank':<10} | {'Dense Rank':<10} | {'RRF Score':<10} | Citation")
    print("-" * 85)
    for idx, row in res_df.iterrows():
        print(f"{row['final_rank']:<6} | {row['chunk_id']:<16} | {str(row['bm25_rank']):<10} | {str(row['dense_rank']):<10} | {row['rrf_score']:<10.6f} | {row['citation'][:35]}...")
    print("="*85)

if __name__ == "__main__":
    main()
