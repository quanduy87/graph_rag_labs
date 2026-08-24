import os
import sys
import re
import pandas as pd
import numpy as np

class DenseRetriever:
    """
    Dense Semantic Retriever for Buoi 14.
    Uses TF-IDF + LSA (Latent Semantic Analysis) dense embeddings or SentenceTransformer.
    Caches embeddings in buoi_14/cache/dense_embeddings.npy.
    """
    def __init__(self, csv_path: str = None):
        self.buoi14_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        if csv_path is None:
            csv_path = os.path.join(self.buoi14_dir, "data", "processed", "chunks_normalized.csv")
            
        self.csv_path = csv_path
        self.df = pd.read_csv(self.csv_path, encoding='utf-8-sig')
        
        self.cache_dir = os.path.join(self.buoi14_dir, "cache")
        os.makedirs(self.cache_dir, exist_ok=True)
        self.cache_file = os.path.join(self.cache_dir, "dense_embeddings.npy")
        
        self.vectorizer = None
        self.svd = None
        self.doc_embeddings = None
        self._init_dense_vectorizer()

    def _init_dense_vectorizer(self):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.decomposition import TruncatedSVD
        
        if os.path.exists(self.cache_file):
            self.doc_embeddings = np.load(self.cache_file)
            
        texts = self.df['text'].tolist()
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)
        tfidf_matrix = self.vectorizer.fit_transform(texts)
        
        n_components = min(128, tfidf_matrix.shape[1] - 1)
        self.svd = TruncatedSVD(n_components=n_components, random_state=42)
        
        if self.doc_embeddings is None or self.doc_embeddings.shape[0] != len(texts):
            self.doc_embeddings = self.svd.fit_transform(tfidf_matrix)
            # Normalize vectors to unit length
            norms = np.linalg.norm(self.doc_embeddings, axis=1, keepdims=True)
            self.doc_embeddings = self.doc_embeddings / (norms + 1e-9)
            np.save(self.cache_file, self.doc_embeddings)
        else:
            self.svd.fit(tfidf_matrix)

    def retrieve(self, query: str, top_k: int = 5) -> pd.DataFrame:
        res_df = self.df.copy()
        
        query_tfidf = self.vectorizer.transform([query])
        query_emb = self.svd.transform(query_tfidf)[0]
        norm_q = np.linalg.norm(query_emb)
        query_emb = query_emb / (norm_q + 1e-9)
        
        sims = np.dot(self.doc_embeddings, query_emb)
        res_df['retrieval_score'] = sims.round(6)
        
        res_df = res_df.sort_values(by='retrieval_score', ascending=False).head(top_k).reset_index(drop=True)
        res_df['rank'] = range(1, len(res_df) + 1)
        res_df['retrieval_method'] = 'Dense'
        res_df['citation'] = res_df.apply(
            lambda r: f"[{r.get('title', 'N/A')} | {r.get('article', 'N/A')} | {r['chunk_id']}]", axis=1
        )
        return res_df[['rank', 'chunk_id', 'document_id', 'text', 'retrieval_score', 'retrieval_method', 'citation']]
