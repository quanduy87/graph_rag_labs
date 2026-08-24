import os
import sys
import pandas as pd
from typing import List, Dict, Any

buoi14_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if buoi14_dir not in sys.path:
    sys.path.insert(0, buoi14_dir)

from src.bm25_retriever import BM25Retriever
from src.dense_retriever import DenseRetriever

class HybridRetriever:
    """
    Hybrid Search Retriever using Reciprocal Rank Fusion (RRF).
    """
    def __init__(self, csv_path: str = None):
        if csv_path is None:
            csv_path = os.path.join(buoi14_dir, "data", "processed", "chunks_normalized.csv")
            
        self.csv_path = csv_path
        self.df = pd.read_csv(self.csv_path, encoding='utf-8-sig')
        self.bm25 = BM25OkapiRetriever(csv_path=self.csv_path) if 'BM25OkapiRetriever' in globals() else BM25Retriever(csv_path=self.csv_path)
        self.dense = DenseRetriever(csv_path=self.csv_path)

    def retrieve(self, query: str, top_k: int = 5, candidate_k: int = 20, k_rrf: int = 60) -> pd.DataFrame:
        bm25_df = self.bm25.retrieve(query, top_k=candidate_k)
        dense_df = self.dense.retrieve(query, top_k=candidate_k)
        
        bm25_ranks = {row['chunk_id']: row['rank'] for _, row in bm25_df.iterrows()}
        dense_ranks = {row['chunk_id']: row['rank'] for _, row in dense_df.iterrows()}
        
        all_chunk_ids = set(bm25_ranks.keys()) | set(dense_ranks.keys())
        
        hybrid_results = []
        for cid in all_chunk_ids:
            b_rank = bm25_ranks.get(cid, None)
            d_rank = dense_ranks.get(cid, None)
            
            # Reciprocal Rank Fusion score calculation
            score_b = 1.0 / (k_rrf + b_rank) if b_rank is not None else 0.0
            score_d = 1.0 / (k_rrf + d_rank) if d_rank is not None else 0.0
            rrf_score = score_b + score_d
            
            row_match = self.df[self.df['chunk_id'] == cid].iloc[0].to_dict()
            citation = f"[{row_match.get('title', 'N/A')} | {row_match.get('article', 'N/A')} | {cid}]"
            
            hybrid_results.append({
                "chunk_id": cid,
                "document_id": str(row_match.get('document_id', '')),
                "text": row_match.get('text', ''),
                "bm25_rank": b_rank if b_rank is not None else "N/A",
                "dense_rank": d_rank if d_rank is not None else "N/A",
                "rrf_score": round(rrf_score, 6),
                "retrieval_score": round(rrf_score, 6),
                "retrieval_method": "Hybrid (RRF)",
                "citation": citation
            })
            
        res_df = pd.DataFrame(hybrid_results).sort_values(by="rrf_score", ascending=False).head(top_k).reset_index(drop=True)
        res_df['final_rank'] = range(1, len(res_df) + 1)
        res_df['rank'] = res_df['final_rank']
        return res_df[['final_rank', 'chunk_id', 'document_id', 'bm25_rank', 'dense_rank', 'rrf_score', 'text', 'citation']]
