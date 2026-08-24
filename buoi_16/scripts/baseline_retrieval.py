import os
import sys
import argparse
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')

# Add buoi_14 root to sys.path
buoi14_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if buoi14_dir not in sys.path:
    sys.path.insert(0, buoi14_dir)

from src.bm25_retriever import BM25Retriever
from src.dense_retriever import DenseRetriever

def main():
    parser = argparse.ArgumentParser(description="Baseline BM25 vs Dense Retrieval CLI")
    parser.add_argument("--query", type=str, default="Thông tư số 01/2014/TT-NHNN về bảo quản vận chuyển tiền mặt", help="Query text")
    parser.add_argument("--top-k", type=int, default=5, help="Top k results")
    args = parser.parse_args()

    print(f"[*] Query: '{args.query}' (Top-{args.top_k})")
    
    bm25 = BM25Retriever()
    dense = DenseRetriever()
    
    bm25_res = bm25.retrieve(args.query, top_k=args.top_k)
    dense_res = dense.retrieve(args.query, top_k=args.top_k)
    
    print("\n" + "="*70)
    print("                           BM25 RESULTS                           ")
    print("="*70)
    for idx, row in bm25_res.iterrows():
        print(f"Rank {row['rank']} | Chunk: {row['chunk_id']} | Doc: {row['document_id']} | Score: {row['retrieval_score']:.4f}")
        print(f"Citation: {row['citation']}")
        print(f"Snippet : {row['text'][:140]}...\n" + "-"*70)

    print("\n" + "="*70)
    print("                           DENSE RESULTS                          ")
    print("="*70)
    for idx, row in dense_res.iterrows():
        print(f"Rank {row['rank']} | Chunk: {row['chunk_id']} | Doc: {row['document_id']} | Score: {row['retrieval_score']:.4f}")
        print(f"Citation: {row['citation']}")
        print(f"Snippet : {row['text'][:140]}...\n" + "-"*70)

if __name__ == "__main__":
    main()
