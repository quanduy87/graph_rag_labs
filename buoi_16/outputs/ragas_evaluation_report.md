# 📊 RAG SYSTEM PERFORMANCE EVALUATION REPORT (RAGAS) — BUỔI 16
**Date**: 2026-08-21 16:25:10
**Generator Model**: `Qwen/Qwen3.5-9B:deepinfra`
**Evaluator / Judger Model**: `openai/gpt-oss-20b:deepinfra`
**Benchmark Questions**: 20 QA Pairs (Golden Dataset)

---

## 🏆 1. Overall Ragas Metrics Scores

| Metric Name | Score (0.0 - 1.0) | Benchmark Target | Status |
|---|---|---|---|
| **Context Precision** | `1.0000` | > 0.70 | ✅ PASS |
| **Context Recall** | `0.8883` | > 0.70 | ✅ PASS |
| **Faithfulness** | `0.9373` | > 0.80 | ✅ PASS |
| **Answer Relevancy** | `0.7159` | > 0.80 | ⚠️ NEED OPTIMIZATION |

---

## 🔬 2. Performance Breakdown by Difficulty & Usecase

### By Difficulty Level:

| Difficulty | Context Precision | Context Recall | Faithfulness | Answer Relevancy |
|---|---|---|---|---|
| `easy` | 1.0000 | 0.8072 | 0.9650 | 0.7000 |
| `hard` | 1.0000 | 0.9417 | 0.9027 | 0.7154 |
| `medium` | 1.0000 | 0.9058 | 0.9374 | 0.7233 |

### By Business Usecase:

| Usecase | Context Precision | Context Recall | Faithfulness | Answer Relevancy |
|---|---|---|---|---|
| `Common` | 1.0000 | 0.9043 | 0.9266 | 0.7167 |
| `HR` | 1.0000 | 0.7874 | 0.9631 | 0.7000 |
| `Risk` | 1.0000 | 0.8871 | 0.9550 | 0.7200 |

---

## 🔍 3. Root Cause Analysis for Low-Scoring Items (< 0.70)

🎉 All benchmark questions achieved scores above the 0.70 threshold!

---

## 🛠️ 4. Recommended Optimization Strategies

1. **Improving Context Recall**: Integrate LLM Query Expansion and Neo4j multi-hop graph retrieval (`CONTAINS`, `NEXT`) to capture missing domain acronyms.
2. **Improving Context Precision**: Fine-tune Cross-Encoder Reranker parameters ($k=60$ RRF fusion weight adjustment) to push relevant chunks to rank 1.
3. **Ensuring High Faithfulness**: Enforce strict system instructions preventing out-of-context reasoning and limit input context length to avoid noise.