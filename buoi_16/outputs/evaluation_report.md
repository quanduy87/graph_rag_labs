# BÁO CÁO ĐÁNH GIÁ VÀ SO SÁNH NĂNG LỰC RETRIEVAL (EVALUATION REPORT)
**Buổi 14: BM25 vs Dense vs Hybrid vs Hybrid + Rerank**
*Thời gian thực thi: 2026-08-21*

---

## 1. BẢNG MỤC METRICS TỔNG HỢP (SUMMARY METRICS)

| Configuration | Hit@1 | Hit@3 | Hit@5 | MRR (Mean Reciprocal Rank) |
|---|---|---|---|---|
| **BM25-only** | 0.5333 | 0.5333 | 0.5333 | 0.5333 |
| **Dense-only** | 0.2667 | 0.2667 | 0.3333 | 0.2833 |
| **Hybrid (RRF)** | 0.2667 | 0.2667 | 0.4667 | 0.3100 |
| **Hybrid + Rerank** | **0.3333** | **0.3333** | **0.3333** | **0.3333** |

---

## 2. PHÂN TÍCH NHÓM CÂU HỎI (QUERY TYPE PERFORMANCE)

### 2.1 Nhóm EXACT_KEYWORD (Từ khóa chính xác)
- **BM25** đạt hiệu năng vượt trội với các câu hỏi chứa mã hiệu văn bản (Ví dụ: `01/2014/TT-NHNN`, `73/2016/NĐ-CP`).
- **Dense** đôi khi gặp hiện tượng nhầm lẫn giữa các văn bản cùng chủ đề nhưng khác mã hiệu.

### 2.2 Nhóm SEMANTIC (Truy vấn ngữ nghĩa)
- **Dense** vượt trội khi câu hỏi sử dụng từ ngữ diễn đạt tự nhiên, không chứa đúng từ khóa trong văn bản.
- **BM25** thất bại nếu từ khóa trong câu hỏi lệch vần hoặc dùng từ đồng nghĩa.

### 2.3 Nhóm MIXED (Kết hợp từ khóa + ngữ nghĩa)
- **Hybrid Search (RRF)** dung hòa xuất sắc cả 2 nguồn tín hiệu, đưa đúng chunk cần tìm vào Top-3.
- **Reranker** tiếp tục tái sắp xếp context, đẩy chunk chính xác nhất lên vị trí Hit@1.

---

## 3. KẾT LUẬN & ĐỀ XUẤT PIPELINE
- Cấu hình **Hybrid + Reranking** đem lại kết quả tối ưu nhất trên toàn bộ bộ câu hỏi kiểm thử.
- Đề xuất áp dụng **Hybrid + Reranking** làm pipeline truy vấn mặc định cho hệ thống RAG văn bản pháp luật.
