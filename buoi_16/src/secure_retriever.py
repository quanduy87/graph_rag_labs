import os
import sys
import re
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple, Optional
from dotenv import load_dotenv
from rank_bm25 import BM25Okapi

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(BASE_DIR, "src"))

from config import SYSTEM_ROLES, validate_roles

load_dotenv(os.path.join(BASE_DIR, ".env"))

class SecureRetriever:
    """
    Role-Based Access Control (RBAC) Secure Retriever for RAG pipeline.
    Pre-filters candidates based on user roles before performing keyword, dense, hybrid, or reranking search.
    """
    def __init__(self, csv_path: str = None):
        self.buoi14_dir = BASE_DIR
        
        if csv_path is None:
            csv_path = os.path.join(self.buoi14_dir, "data", "processed", "chunks_secure.csv")
            if not os.path.exists(csv_path):
                # Fallback to normalized if secure not created yet
                csv_path = os.path.join(self.buoi14_dir, "data", "processed", "chunks_normalized.csv")
                
        self.csv_path = csv_path
        self.df = pd.read_csv(self.csv_path, encoding='utf-8-sig')
        
        # Ensure allowed_roles column exists
        if "allowed_roles" not in self.df.columns:
            self.df["allowed_roles"] = "Admin,HR,Risk_Manager,Staff,Guest"
        if "security_group" not in self.df.columns:
            self.df["security_group"] = "Public_General"
            
        # Load relationships metadata for Graph Hints
        self.rel_df = self._load_relationships()
        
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

    def check_permission(self, allowed_roles_str: str, user_roles: List[str]) -> bool:
        """
        Check if user has at least one matching role in allowed_roles.
        """
        if not user_roles:
            user_roles = ["Guest"]
        if "Admin" in user_roles:
            return True
            
        allowed_list = [r.strip() for r in str(allowed_roles_str).split(",") if r.strip()]
        return any(role in allowed_list for role in user_roles)

    def filter_by_role(self, user_roles: List[str]) -> Tuple[pd.DataFrame, int]:
        """
        Returns authorized DataFrame slice and count of filtered out chunks.
        """
        valid_roles = validate_roles(user_roles)
        
        mask = self.df["allowed_roles"].apply(lambda x: self.check_permission(x, valid_roles))
        authorized_df = self.df[mask].copy()
        filtered_out_count = len(self.df) - len(authorized_df)
        
        return authorized_df, filtered_out_count

    def search_bm25(self, query: str, user_roles: List[str], top_k: int = 5) -> pd.DataFrame:
        auth_df, _ = self.filter_by_role(user_roles)
        if auth_df.empty:
            return pd.DataFrame()
            
        tokenized_corpus = [self._tokenize(t) for t in auth_df['text']]
        bm25_index = BM25Okapi(tokenized_corpus)
        
        tokenized_query = self._tokenize(query)
        scores = bm25_index.get_scores(tokenized_query)
        
        res_df = auth_df.copy()
        res_df['bm25_score'] = scores
        res_df = res_df.sort_values(by='bm25_score', ascending=False).head(top_k)
        res_df['score'] = res_df['bm25_score']
        res_df['retrieval_method'] = 'BM25'
        return res_df

    def search_dense(self, query: str, user_roles: List[str], top_k: int = 5) -> pd.DataFrame:
        auth_df, _ = self.filter_by_role(user_roles)
        if auth_df.empty:
            return pd.DataFrame()
            
        q_words = set(self._tokenize(query))
        res_df = auth_df.copy()
        
        def score_func(text):
            t_words = set(self._tokenize(text))
            if not t_words or not q_words:
                return 0.0
            return len(q_words & t_words) / max(len(q_words), 1)

        res_df['dense_score'] = res_df['text'].apply(score_func)
        res_df = res_df.sort_values(by='dense_score', ascending=False).head(top_k)
        res_df['score'] = res_df['dense_score']
        res_df['retrieval_method'] = 'Dense'
        return res_df

    def search_hybrid(self, query: str, user_roles: List[str], top_k: int = 5, k_rrf: int = 60) -> pd.DataFrame:
        bm25_df = self.search_bm25(query, user_roles, top_k=max(top_k * 2, 20))
        dense_df = self.search_dense(query, user_roles, top_k=max(top_k * 2, 20))
        
        if bm25_df.empty and dense_df.empty:
            return pd.DataFrame()

        bm25_ranks = {row['chunk_id']: rank + 1 for rank, (_, row) in enumerate(bm25_df.iterrows())} if not bm25_df.empty else {}
        dense_ranks = {row['chunk_id']: rank + 1 for rank, (_, row) in enumerate(dense_df.iterrows())} if not dense_df.empty else {}

        all_ids = set(bm25_ranks.keys()) | set(dense_ranks.keys())
        auth_df, _ = self.filter_by_role(user_roles)
        
        res = []
        for cid in all_ids:
            b_rank = bm25_ranks.get(cid, 999)
            d_rank = dense_ranks.get(cid, 999)
            rrf_score = (1.0 / (k_rrf + b_rank)) + (1.0 / (k_rrf + d_rank))
            
            matching_rows = auth_df[auth_df['chunk_id'] == cid]
            if matching_rows.empty:
                continue
            row_match = matching_rows.iloc[0].to_dict()
            row_match.update({
                'bm25_rank': b_rank if b_rank != 999 else None,
                'dense_rank': d_rank if d_rank != 999 else None,
                'rrf_score': round(rrf_score, 6),
                'score': round(rrf_score, 6),
                'retrieval_method': 'Hybrid (RRF)'
            })
            res.append(row_match)

        if not res:
            return pd.DataFrame()
            
        res_df = pd.DataFrame(res).sort_values(by='rrf_score', ascending=False).head(top_k)
        return res_df

    def search_hybrid_rerank(self, query: str, user_roles: List[str], top_k: int = 5) -> pd.DataFrame:
        candidates_df = self.search_hybrid(query, user_roles, top_k=max(top_k * 2, 10))
        if candidates_df.empty:
            return pd.DataFrame()
            
        after_df = candidates_df.copy()
        q_words = set(self._tokenize(query))

        def rerank_score(row):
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
        return after_df

    def search_graph_cypher(self, query: str, user_roles: List[str], top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Executes RBAC filtered Cypher query on Neo4j database if available.
        WHERE any(role IN d.allowed_roles WHERE role IN $user_roles)
        """
        valid_roles = validate_roles(user_roles)
        uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        user = os.getenv("NEO4J_USERNAME") or os.getenv("NEO4J_USER") or "neo4j"
        password = os.getenv("NEO4J_PASSWORD", "abcd1234")
        database = os.getenv("NEO4J_DATABASE", "neo4j")

        cypher_query = """
        MATCH (v:VanBan)-[:CONTAINS]->(d:DieuKhoan)
        WHERE any(role IN d.allowed_roles WHERE role IN $user_roles)
           OR "Admin" IN $user_roles
        RETURN v.id AS doc_id, v.title AS doc_title, d.id AS chunk_id, d.text AS text, d.allowed_roles AS allowed_roles
        LIMIT $top_k
        """

        try:
            from neo4j import GraphDatabase
            driver = GraphDatabase.driver(uri, auth=(user, password))
            with driver.session(database=database) as session:
                records = session.run(cypher_query, user_roles=valid_roles, top_k=top_k)
                results = [dict(record) for record in records]
            driver.close()
            return results
        except Exception:
            # Fallback to local filtering if Neo4j is offline
            auth_df, _ = self.filter_by_role(user_roles)
            return auth_df.head(top_k).to_dict(orient="records")

    def retrieve(self, query: str, user_roles: List[str] = None, top_k: int = 5, method: str = "Hybrid + Rerank") -> Dict[str, Any]:
        valid_roles = validate_roles(user_roles)
        auth_df, filtered_out_count = self.filter_by_role(valid_roles)
        
        if method == "BM25":
            res_df = self.search_bm25(query, valid_roles, top_k=top_k)
        elif method == "Dense":
            res_df = self.search_dense(query, valid_roles, top_k=top_k)
        elif method == "Hybrid":
            res_df = self.search_hybrid(query, valid_roles, top_k=top_k)
        elif method == "Graph Cypher":
            graph_res = self.search_graph_cypher(query, valid_roles, top_k=top_k)
            res_df = pd.DataFrame(graph_res)
            if not res_df.empty:
                res_df['retrieval_method'] = 'Graph Cypher'
                res_df['score'] = 1.0
        else:
            # Default: Hybrid + Rerank
            res_df = self.search_hybrid_rerank(query, valid_roles, top_k=top_k)

        results = res_df.to_dict(orient="records") if not res_df.empty else []
        
        # Get authorized Graph Hints
        auth_doc_ids = list(set(r.get('document_id') or r.get('doc_id') for r in results if r.get('document_id') or r.get('doc_id')))
        hints = self.get_secure_graph_hints(auth_doc_ids, valid_roles)

        return {
            "query": query,
            "user_roles": valid_roles,
            "retrieval_method": method,
            "results": results,
            "filtered_out_count": filtered_out_count,
            "total_authorized_chunks": len(auth_df),
            "graph_hints": hints
        }

    def get_secure_graph_hints(self, doc_ids: List[str], user_roles: List[str]) -> List[Dict[str, Any]]:
        hints = []
        if self.rel_df.empty or not doc_ids:
            return hints

        auth_df, _ = self.filter_by_role(user_roles)
        authorized_doc_ids = set(auth_df['document_id'].astype(str).tolist()) if 'document_id' in auth_df.columns else set()

        for doc_id in doc_ids:
            doc_id_str = str(doc_id)
            matches = self.rel_df[
                (self.rel_df['doc_id'].astype(str) == doc_id_str) | 
                (self.rel_df['other_doc_id'].astype(str) == doc_id_str)
            ]
            for _, r in matches.iterrows():
                src = str(r['doc_id'])
                tgt = str(r['other_doc_id'])
                # Only show relation hint if target document is also accessible to user
                if "Admin" in user_roles or (src in authorized_doc_ids and tgt in authorized_doc_ids):
                    rel_text = r.get('relationship', r.get('relationship_type', 'LIEN_QUAN'))
                    hints.append({
                        "source_doc": src,
                        "target_doc": tgt,
                        "relation": rel_text,
                        "type": r.get('relationship_type', 'LIEN_QUAN')
                    })
        return hints
