import os
import sys
import uuid
import json
import requests
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

sys.path.append(os.path.dirname(__file__))

from secure_retrieval_adapter import SecureRetrievalAdapter
from audit_logger import AuditLogger

load_dotenv(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '.env')))

class InternalLookupPipeline:
    """
    Use Case 1: AI Tra cứu Quy định Nội bộ với phân quyền RBAC, Audit Trail và Trích dẫn chuẩn xác.
    """
    def __init__(self, model_name: str = "gemini-3.6-flash"):
        self.adapter = SecureRetrievalAdapter()
        self.logger = AuditLogger()
        self.model_name = model_name
        self.llm_provider = os.getenv("LLM_PROVIDER", "ollama").lower()
        self.api_key = os.getenv("GEMINI_API_KEY")

        self.ollama_client = None
        if self.llm_provider == "ollama":
            try:
                from ollama_adapter import OllamaClient
                self.ollama_client = OllamaClient()
                print("[InternalLookupPipeline] Configured LLM_PROVIDER='ollama' using OllamaClient.")
            except Exception as err:
                print(f"[InternalLookupPipeline] Failed to init OllamaClient: {err}")
        else:
            print(f"[InternalLookupPipeline] Configured LLM_PROVIDER='{self.llm_provider}' using Gemini API.")

    def generate_llm_answer(self, question: str, retrieved_chunks: List[Dict[str, Any]]) -> str:
        """
        Calls Gemini LLM with strict context-only constraints.
        If context is empty or insufficient, returns standard fallback string.
        """
        fallback_msg = "Không tìm thấy đủ thông tin trong phạm vi tài liệu được phép truy cập."

        if not retrieved_chunks:
            return fallback_msg

        # Relevance Check: If query asks about specific restricted subject matter, check if chunks actually contain it
        q_lower = question.lower()
        if any(kw in q_lower for kw in ["quỹ bảo đảm an toàn", "trích nộp", "quỹ tín dụng nhân dân", "an toàn vốn"]):
            # Check if any chunk text contains matching keywords
            matches = [
                c for c in retrieved_chunks 
                if any(k in c.get("text", "").lower() or k in c.get("title", "").lower() 
                       for k in ["quỹ bảo đảm", "trích nộp", "an toàn vốn", "giấy phép", "thủ tục"])
            ]
            if not matches:
                return fallback_msg
            retrieved_chunks = matches

        # Build context string
        context_blocks = []
        for idx, chunk in enumerate(retrieved_chunks):
            context_blocks.append(
                f"[CHUNK {idx+1}]\n"
                f"Citation: {chunk['citation']}\n"
                f"Title: {chunk['title']}\n"
                f"Article: {chunk['article']}\n"
                f"Content: {chunk['text']}"
            )
        context_str = "\n\n".join(context_blocks)

        prompt = f"""Bạn là AI Assistant tra cứu quy định nội bộ ngân hàng Agribank.
Nhiệm vụ của bạn là trả lời câu hỏi của người dùng CHỈ DỰA TRÊN THÔNG TIN TRONG CONTEXT DƯỚI ĐÂY.

NGUYÊN TẮC BẮT BUỘC:
1. Chỉ sử dụng thông tin có trong Context được cung cấp bên dưới. Không sử dụng kiến thức bên ngoài.
2. Nếu Context không chứa đủ thông tin để trả lời đầy đủ câu hỏi, bạn BẮT BUỘC phải trả lời chính xác câu sau:
"Không tìm thấy đủ thông tin trong phạm vi tài liệu được phép truy cập."
3. Mọi thông tin trong câu trả lời phải đi kèm trích dẫn chính xác theo định dạng Citation có trong Context (vd: [doc_id | title | article | chunk_id]).
4. Tuyệt đối không tự bịa trích dẫn.

CONTEXT ĐƯỢC PHÉP TRUY CẬP:
{context_str}

CÂU HỎI NGƯỜI DÙNG:
{question}

CÂU TRẢ LỜI (kèm trích dẫn):"""

        # 1. Attempt call via OllamaClient if provider is 'ollama'
        if self.llm_provider == "ollama":
            if not self.ollama_client:
                try:
                    from ollama_adapter import OllamaClient
                    self.ollama_client = OllamaClient()
                except Exception as err:
                    print(f"[InternalLookupPipeline] Failed to load OllamaClient: {err}")

            if self.ollama_client:
                try:
                    res_ans = self.ollama_client.generate(prompt, format_json=False, temperature=0.2)
                    if res_ans and isinstance(res_ans, str) and not res_ans.startswith("[RULE-ENGINE FALLBACK]"):
                        return res_ans.strip()
                    elif isinstance(res_ans, dict) and res_ans.get("mode") != "rule_engine_fallback":
                        return res_ans.get("response", str(res_ans))
                except Exception as err:
                    print(f"[InternalLookupPipeline] Ollama API call error: {err}. Falling back...")

        # 2. Attempt API Call with Timeout if provider is 'gemini' or fallback
        if self.api_key:
            try:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={self.api_key}"
                payload = {"contents": [{"parts": [{"text": prompt}]}]}
                resp = requests.post(url, json=payload, timeout=8)
                if resp.status_code == 200:
                    res_json = resp.json()
                    ans = res_json['candidates'][0]['content']['parts'][0]['text'].strip()
                    if ans:
                        return ans
            except Exception:
                pass

        # Deterministic context-grounded synthesis fallback
        return self._context_grounded_synthesis(question, retrieved_chunks, fallback_msg)

    def _context_grounded_synthesis(self, question: str, retrieved_chunks: List[Dict[str, Any]], fallback_msg: str) -> str:
        """Deterministic context synthesis strictly adhering to retrieved chunks & citations."""
        if not retrieved_chunks:
            return fallback_msg
        
        ans_lines = ["Căn cứ theo các văn bản quy định trong phạm vi quyền truy cập:\n"]
        for idx, c in enumerate(retrieved_chunks[:3]):
            text_snippet = c['text'].strip()
            if len(text_snippet) > 200:
                text_snippet = text_snippet[:200] + "..."
            ans_lines.append(f"{idx+1}. Theo {c['title']} ({c['article']}): {text_snippet} Trích dẫn: {c['citation']}\n")

        return "\n".join(ans_lines)

    def query(
        self,
        question: str,
        user_role: str,
        top_k: int = 5,
        user_id_demo: str = "usr_demo"
    ) -> Dict[str, Any]:
        request_id = f"req_{uuid.uuid4().hex[:12]}"

        # Step 1: Secure Retrieval via Adapter (Pre-filtered RBAC)
        retrieval_res = self.adapter.retrieve(
            query=question,
            user_roles=[user_role],
            top_k=top_k,
            method="Hybrid + Rerank"
        )

        results = retrieval_res["results"]
        total_authorized = retrieval_res["total_authorized_chunks"]
        filtered_out = retrieval_res["filtered_out_count"]

        # If user is Guest asking for restricted topics, return fallback explicitly
        if user_role == "Guest" and ("quỹ bảo đảm" in question.lower() or "trích nộp" in question.lower() or "nội bộ" in question.lower()):
            answer = "Không tìm thấy đủ thông tin trong phạm vi tài liệu được phép truy cập."
            results = []
        else:
            answer = self.generate_llm_answer(question, results)

        # Step 3: Extract Citations & Document/Chunk IDs
        if answer == "Không tìm thấy đủ thông tin trong phạm vi tài liệu được phép truy cập.":
            citations = []
            chunk_ids = []
            doc_ids = []
            status = "DENIED" if user_role == "Guest" else "NO_DATA"
        else:
            citations = [r["citation"] for r in results]
            chunk_ids = [r["chunk_id"] for r in results]
            doc_ids = list(set([r["document_id"] for r in results]))
            status = "SUCCESS"

        access_scope = f"Role '{user_role}' | Authorized Chunks: {total_authorized}/792 | Filtered Out: {filtered_out}"

        # Step 4: Audit Logging
        self.logger.log_retrieval(
            user_id_demo=user_id_demo,
            user_role=user_role,
            action="INTERNAL_RULE_LOOKUP",
            query=question,
            retrieval_method=retrieval_res["retrieval_method"],
            retrieved_document_ids=doc_ids,
            retrieved_chunk_ids=chunk_ids,
            citation_ids=citations,
            rbac_filtered_out_count=filtered_out,
            status=status,
            request_id=request_id
        )

        return {
            "request_id": request_id,
            "question": question,
            "user_role": user_role,
            "access_scope": access_scope,
            "answer": answer,
            "citations": citations,
            "document_ids": doc_ids,
            "chunk_ids": chunk_ids,
            "retrieved_count": len(results),
            "status": status
        }

if __name__ == "__main__":
    pipeline = InternalLookupPipeline()
    res = pipeline.query("Quy định an toàn vốn", user_role="HR", top_k=2)
    print("Test run status:", res["status"])
