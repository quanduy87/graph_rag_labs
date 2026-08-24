import os
import sys
import re
import pandas as pd
from typing import List, Dict, Any
from rank_bm25 import BM25Okapi

class BM25Retriever:
    """
    BM25 Lexical Retriever for Buoi 14.
    """
    def __init__(self, csv_path: str = None):
        if csv_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            csv_path = os.path.join(base_dir, "data", "processed", "chunks_normalized.csv")
            
        self.csv_path = csv_path
        self.df = pd.read_csv(self.csv_path, encoding='utf-8-sig')
        self._init_bm25()

    def _tokenize(self, text: str) -> List[str]:
        text = str(text).lower()
        # Keep document codes, article numbers, and Vietnamese words
        words = re.findall(r'\w+', text)
        return words

    def _init_bm25(self):
        corpus = [self._tokenize(t) for t in self.df['text']]
        self.bm25 = BM25Okapi(corpus)

    def retrieve(self, query: str, top_k: int = 5) -> pd.DataFrame:
        tokenized_query = self._tokenize(query)
        scores = self.bm25.get_scores(tokenized_query)
        res_df = self.df.copy()
        res_df['retrieval_score'] = scores
        res_df = res_df.sort_values(by='retrieval_score', ascending=False).head(top_k).reset_index(drop=True)
        res_df['rank'] = range(1, len(res_df) + 1)
        res_df['retrieval_method'] = 'BM25'
        
        # Build citation field
        res_df['citation'] = res_df.apply(
            lambda r: f"[{r.get('title', 'N/A')} | {r.get('article', 'N/A')} | {r['chunk_id']}]", axis=1
        )
        return res_df[['rank', 'chunk_id', 'document_id', 'text', 'retrieval_score', 'retrieval_method', 'citation']]
