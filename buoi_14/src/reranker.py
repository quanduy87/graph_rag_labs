import os
import sys
import re
import pandas as pd
import numpy as np

class CrossEncoderReranker:
    """
    Neural CrossEncoder Reranker using cross-encoder/ms-marco-MiniLM-L-6-v2.
    """
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        self.model_name = model_name
        self.model = None
        self._init_model()

    def _init_model(self):
        try:
            from sentence_transformers import CrossEncoder
            self.model = CrossEncoder(self.model_name)
        except Exception as e:
            print(f"[!] Warning init CrossEncoder ({self.model_name}): {e}")
            self.model = None

    def rerank(self, query: str, candidate_df: pd.DataFrame, top_k: int = 5) -> pd.DataFrame:
        res_df = candidate_df.copy()
        
        if self.model is not None:
            pairs = [[query, str(row['text'])] for _, row in res_df.iterrows()]
            scores = self.model.predict(pairs)
            res_df['rerank_score'] = [round(float(s), 6) for s in scores]
        else:
            q_words = set(re.findall(r'\w+', str(query).lower()))
            def fallback_score(row):
                t_words = set(re.findall(r'\w+', str(row['text']).lower()))
                overlap = len(q_words & t_words) / max(len(q_words), 1)
                rrf_s = row.get('rrf_score', 0.0)
                return round(0.6 * rrf_s + 0.4 * overlap, 6)
            res_df['rerank_score'] = res_df.apply(fallback_score, axis=1)
            
        res_df = res_df.sort_values(by='rerank_score', ascending=False).head(top_k).reset_index(drop=True)
        res_df['final_rank'] = range(1, len(res_df) + 1)
        res_df['rank'] = res_df['final_rank']
        return res_df
