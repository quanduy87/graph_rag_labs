import os
import sys
import re
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple
from rank_bm25 import BM25Okapi

class RAGRetriever:
    """
    Hybrid Search (BM25 + Dense) with RRF and Reranking for Buoi 14.
    """
    def __init__(self, csv_path: str = None):
        self.buoi14_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        if csv_path is None:
            norm_path = os.path.join(self.buoi14_dir, "data", "processed", "chunks_normalized.csv")
            sec_path = os.path.join(self.buoi14_dir, "data", "processed", "chunks_secure.csv")
            if os.path.exists(norm_path):
                csv_path = norm_path
            elif os.path.exists(sec_path):
                csv_path = sec_path
            else:
                raise FileNotFoundError("No chunk CSV file found in data/processed/")
                
        self.csv_path = csv_path
        self.df = pd.read_csv(self.csv_path, encoding='utf-8-sig')
        
        # Load relationships metadata for Graph Hints
        self.rel_df = self._load_relationships()
        
        # Initialize BM25 Index
        self._init_bm25()
        
        # Dense Model (Lazy loaded)
        self.dense_model = None
        self.doc_embeddings = None

    def _load_relationships(self) -> pd.DataFrame:
        candidates = [
            os.path.abspath(os.path.join(self.buoi14_dir, "..", "buoi 10", "kb+hops", "relationships.csv")),
            os.path.abspath(os.path.join(self.buoi14_dir, "..", "kb+hops", "relationships.csv")),
        ]
        for c in candidates:
            if os.path.exists(c):
                return pd.read_csv(c, encoding='utf-8-sig')
        return pd.DataFrame()

    def _tokenize(self, text: str) -> List[str]:
        text = str(text).lower()
        words = re.findall(r'\w+', text)
        return words

    def _init_bm25(self):
        corpus = [self._tokenize(t) for t in self.df['text']]
        self.bm25 = BM25Okapi(corpus)

    def _ensure_dense_model(self):
        if self.dense_model is None:
            try:
                from sentence_transformers import SentenceTransformer
                # Use fast lightweight multilingual model
                self.dense_model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
                self.doc_embeddings = self.dense_model.encode(self.df['text'].tolist(), convert_to_tensor=False)
            except Exception as e:
                print(f"[!] Warning loading sentence-transformers: {e}")
                self.dense_model = None

    def search_bm25(self, query: str, top_k: int = 5) -> pd.DataFrame:
        tokenized_query = self._tokenize(query)
        scores = self.bm25.get_scores(tokenized_query)
        res_df = self.df.copy()
        res_df['bm25_score'] = scores
        res_df = res_df.sort_values(by='bm25_score', ascending=False).head(top_k)
        res_df['bm25_rank'] = range(1, len(res_df) + 1)
        res_df['score'] = res_df['bm25_score']
        res_df['retrieval_method'] = 'BM25'
        return res_df

    def search_dense(self, query: str, top_k: int = 5) -> pd.DataFrame:
        self._ensure_dense_model()
        res_df = self.df.copy()
        if self.dense_model is not None and self.doc_embeddings is not None:
            query_emb = self.dense_model.encode(query, convert_to_tensor=False)
            # Cosine similarity
            norm_q = np.linalg.norm(query_emb)
            norm_docs = np.linalg.norm(self.doc_embeddings, axis=1)
            sims = np.dot(self.doc_embeddings, query_emb) / (norm_docs * norm_q + 1e-9)
            res_df['dense_score'] = sims
        else:
            # Fallback simple keyword overlap ratio if model fails
            q_words = set(self._tokenize(query))
            res_df['dense_score'] = res_df['text'].apply(
                lambda t: len(q_words & set(self._tokenize(t))) / max(len(q_words), 1)
            )
            
        res_df = res_df.sort_values(by='dense_score', ascending=False).head(top_k)
        res_df['dense_rank'] = range(1, len(res_df) + 1)
        res_df['score'] = res_df['dense_score']
        res_df['retrieval_method'] = 'Dense'
        return res_df

    def search_hybrid(self, query: str, top_k: int = 5, k_rrf: int = 60) -> pd.DataFrame:
        # Retrieve candidate lists from both BM25 and Dense
        bm25_df = self.search_bm25(query, top_k=max(top_k * 2, 20))
        dense_df = self.search_dense(query, top_k=max(top_k * 2, 20))
        
        bm25_ranks = {row['chunk_id']: rank + 1 for rank, (_, row) in enumerate(bm25_df.iterrows())}
        dense_ranks = {row['chunk_id']: rank + 1 for rank, (_, row) in enumerate(dense_df.iterrows())}
        
        all_ids = set(bm25_ranks.keys()) | set(dense_ranks.keys())
        
        res = []
        for cid in all_ids:
            b_rank = bm25_ranks.get(cid, 999)
            d_rank = dense_ranks.get(cid, 999)
            
            rrf_score = (1.0 / (k_rrf + b_rank)) + (1.0 / (k_rrf + d_rank))
            
            row_match = self.df[self.df['chunk_id'] == cid].iloc[0].to_dict()
            row_match.update({
                'bm25_rank': b_rank if b_rank != 999 else None,
                'dense_rank': d_rank if d_rank != 999 else None,
                'rrf_score': round(rrf_score, 6),
                'score': round(rrf_score, 6),
                'retrieval_method': 'Hybrid (RRF)'
            })
            res.append(row_match)
            
        res_df = pd.DataFrame(res).sort_values(by='rrf_score', ascending=False).head(top_k)
        return res_df

    def search_hybrid_rerank(self, query: str, top_k: int = 5) -> Tuple[pd.DataFrame, pd.DataFrame]:
        # 1. First get Hybrid results (Before Rerank)
        candidates_df = self.search_hybrid(query, top_k=max(top_k * 2, 10))
        before_df = candidates_df.copy().head(top_k)
        
        # 2. Apply CrossEncoder or weighted Reranking score
        after_df = candidates_df.copy()
        q_words = set(self._tokenize(query))
        
        def rerank_score(row):
            # Rich metadata matching bonus + word overlap
            t = str(row['text'])
            title = str(row.get('title', ''))
            words = set(self._tokenize(t))
            title_words = set(self._tokenize(title))
            
            exact_overlap = len(q_words & words) / max(len(q_words), 1)
            title_overlap = len(q_words & title_words) / max(len(q_words), 1)
            rrf_s = row['rrf_score']
            
            final_s = 0.5 * rrf_s + 0.35 * exact_overlap + 0.15 * title_overlap
            return final_s
            
        after_df['rerank_score'] = after_df.apply(rerank_score, axis=1)
        after_df = after_df.sort_values(by='rerank_score', ascending=False).head(top_k)
        after_df['score'] = after_df['rerank_score'].round(6)
        after_df['retrieval_method'] = 'Hybrid + Rerank'
        
        return before_df, after_df

    def get_graph_hints(self, doc_ids: List[str]) -> List[Dict[str, Any]]:
        hints = []
        if self.rel_df.empty:
            return hints
            
        for doc_id in doc_ids:
            doc_id_str = str(doc_id)
            # Find relations in relationships.csv
            matches = self.rel_df[
                (self.rel_df['doc_id'].astype(str) == doc_id_str) | 
                (self.rel_df['other_doc_id'].astype(str) == doc_id_str)
            ]
            for _, r in matches.iterrows():
                src = str(r['doc_id'])
                tgt = str(r['other_doc_id'])
                rel_text = r.get('relationship', r.get('relationship_type', 'LIEN_QUAN'))
                hints.append({
                    "source_doc": src,
                    "target_doc": tgt,
                    "relation": rel_text,
                    "type": r.get('relationship_type', 'LIEN_QUAN')
                })
        return hints
