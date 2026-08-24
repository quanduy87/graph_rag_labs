# Buổi 14: Hybrid Search + Reranking + Mini Knowledge Graph

Thư mục chứa toàn bộ dữ liệu, mã nguồn và kết quả thực hiện cho Buổi 14.

---

## Cấu trúc Thư mục

```text
buoi_14/
├── app.py                              # Streamlit Demo App (Prompt 8)
├── README.md                           # Hướng dẫn và lịch sử các câu lệnh chạy
├── .env                                # Biến môi trường
├── buoi14.md                           # Hướng dẫn bài lab Buổi 14
├── buoi15.md                           # Hướng dẫn bài lab Buổi 15
├── data/
│   ├── eval/                           # Bộ dữ liệu QA và kết quả RAGAS
│   └── processed/
│       ├── chunks_normalized.csv       # Corpus chuẩn hóa từ kb+hops/ (Prompt 1)
│       └── chunks_secure.csv           # Chunks kèm phân quyền RBAC
├── outputs/
│   ├── inspection_report.md            # Báo cáo kiểm tra môi trường (Prompt 0)
│   └── ragas_evaluation_report.md      # Báo cáo đánh giá RAGAS
├── scripts/
│   ├── prepare_corpus.py               # Script chuẩn hóa dữ liệu nguồn
│   └── evaluate_rag_pipeline.py         # Script đánh giá RAG pipeline
└── src/
    ├── __init__.py
    ├── retriever.py                    # Module RAGRetriever (BM25, Dense, Hybrid RRF, Rerank)
    └── secure_retriever.py             # Module bộ lọc truy vấn bảo mật phân quyền RBAC
```

---

## Hướng Dẫn Chạy (Execution Commands)

### 1. Chuẩn hóa Corpus dữ liệu nguồn (Prompt 1)
Chạy script chuẩn hóa dữ liệu từ `kb+hops/` (chỉ đọc) để tạo `buoi_14/data/processed/chunks_normalized.csv`:

```bash
.\.venv\Scripts\python.exe scripts/prepare_corpus.py
```

---

### 2. Chạy ứng dụng Demo Streamlit (Prompt 8)
Chạy ứng dụng giao diện trực quan Streamlit để tương tác tìm kiếm:

```bash
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8502
```

#### 🌐 URL ứng dụng Streamlit đang hoạt động:
- **Local URL**: `http://localhost:8502`
- **Network URL**: `http://192.168.0.174:8502`

#### 💡 Cách sử dụng giao diện Streamlit:
1. **Nhập câu hỏi**: Nhập từ khóa hoặc câu hỏi tự nhiên vào ô `Câu hỏi`.
2. **Chọn phương pháp (Method)**:
   - `BM25`: Tìm kiếm từ khóa chính xác.
   - `Dense`: Tìm kiếm ngữ nghĩa bằng mô hình Vector Embedding (`paraphrase-multilingual-MiniLM-L12-v2`).
   - `Hybrid`: Kết hợp BM25 + Dense thông qua thuật toán **Reciprocal Rank Fusion (RRF)** (`k=60`).
   - `Hybrid + Rerank`: Kết hợp Hybrid RRF kèm bước đánh giá lại thứ hạng (Reranker), hiển thị bảng so sánh **BEFORE RERANK** và **AFTER RERANK**.
3. **Tuỳ chỉnh Top-k**: Điều chỉnh thanh trượt số lượng kết quả muốn trích xuất (1 - 20).
4. **Xem kết quả & Citation**: Mỗi kết quả hiển thị thứ hạng, `chunk_id`, `document_id`, `score`, thông tin trích dẫn đầy đủ (Tiêu đề, Số ký hiệu, Ngày hiệu lực) và nội dung chunk.
5. **Graph Hints**: Hiển thị mối liên hệ trực tiếp giữa các văn bản trích xuất trong Knowledge Graph.

#### 🛑 Cách dừng ứng dụng Streamlit:
- Trên terminal/PowerShell, nhấn phím `Ctrl + C`.
