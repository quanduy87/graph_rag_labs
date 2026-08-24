# BÁO CÁO KIỂM TRA DỰ ÁN VÀ DỮ LIỆU BAN ĐẦU (INSPECTION REPORT)
**Buổi 14: Hybrid Search + Reranking + Mini Knowledge Graph**
*Thời gian thực hiện: 2026-08-21*

---

## 1. TỔNG QUAN CẤU TRÚC THƯ MỤC `buoi_14/`

```text
buoi_14/
├── .env                              # Biến môi trường (API Key, HF_TOKEN, Neo4j credentials)
├── .venv/                            # Thư mục môi trường ảo Python 3.14.6
├── buoi14.md                         # Tài liệu hướng dẫn buổi 14
├── buoi15.md                         # Tài liệu tham khảo buổi 15
├── data/
│   ├── eval/
│   │   ├── evaluation_results.csv    # Kết quả đánh giá RAGAS 4 chỉ số
│   │   └── qa_dataset.csv            # Bộ dữ liệu 20 câu hỏi kiểm thử (Golden QA)
│   └── processed/
│       └── chunks_secure.csv         # Chunk dữ liệu kèm phân quyền RBAC
├── outputs/
│   ├── inspection_report.md          # Báo cáo kiểm tra hiện tại
│   └── ragas_evaluation_report.md    # Báo cáo tổng hợp đánh giá RAGAS
├── scripts/
│   └── evaluate_rag_pipeline.py      # Script đánh giá tự động RAG pipeline
└── src/
    ├── __init__.py
    └── secure_retriever.py           # Module bộ lọc truy vấn bảo mật phân quyền RBAC
```

### Danh sách các file phân loại theo định dạng:
- **Python (`.py`)**: `src/secure_retriever.py`, `src/__init__.py`, `scripts/evaluate_rag_pipeline.py`
- **Markdown (`.md`)**: `buoi14.md`, `buoi15.md`, `outputs/ragas_evaluation_report.md`, `outputs/inspection_report.md`
- **CSV (`.csv`)**: `data/eval/evaluation_results.csv`, `data/eval/qa_dataset.csv`, `data/processed/chunks_secure.csv`
- **JSON (`.json`)**: Không có
- **Requirements (`requirements.txt`)**: Không có trong thư mục `buoi_14/` (các package được quản lý sẵn trong `.venv`)
- **Environment (`.env`)**: `.env` (Đã có sẵn)

---

## 2. PHÂN TÍCH VÀ ĐỌC TRỰC TIẾP 3 FILE DỮ LIỆU NGUỒN (`kb+hops/`)

Đường dẫn dữ liệu nguồn: `graph_rag_labs/buoi 10/kb+hops/` (Dữ liệu nguồn chỉ đọc, không copy, move, sửa hay ghi đè).

### 2.1 File `metadata.csv`
- **Số dòng (Row count)**: 15 dòng (15 văn bản pháp lý)
- **Số cột (Columns)**: 17 cột: `id`, `title`, `so_ky_hieu`, `ngay_ban_hanh`, `loai_van_ban`, `ngay_co_hieu_luc`, `ngay_het_hieu_luc`, `nguon_thu_thap`, `ngay_dang_cong_bao`, `nganh`, `linh_vuc`, `co_quan_ban_hanh`, `chuc_danh`, `nguoi_ky`, `pham_vi`, `thong_tin_ap_dung`, `tinh_trang_hieu_luc`
- **Encoding**: `utf-8-sig` (UTF-8 có BOM)
- **Số dòng trùng lặp (Duplicates)**: 0
- **Số lượng Giá trị khuyết thiếu (Null counts)**:
  - 0 null: `id`, `title`, `so_ky_hieu`, `ngay_ban_hanh`, `loai_van_ban`, `co_quan_ban_hanh`, `chuc_danh`, `nguoi_ky`, `pham_vi`, `tinh_trang_hieu_luc`
  - 1 null (6.7%): `ngay_co_hieu_luc`
  - 2 nulls (13.3%): `linh_vuc`
  - 3 nulls (20.0%): `nganh`
  - 5 nulls (33.3%): `nguon_thu_thap`
  - 11 nulls (73.3%): `ngay_dang_cong_bao`
  - 14 nulls (93.3%): `ngay_het_hieu_luc`
  - 15 nulls (100.0%): `thong_tin_ap_dung`
- **Khóa có thể sử dụng (Usable Keys)**: `id` (Primary Key), `so_ky_hieu` (Business Identifier Unique)
- **Trường text phù hợp cho Retrieval**: `title`, `loai_van_ban`, `linh_vuc`, `nganh`
- **Metadata phù hợp cho Citation**: `so_ky_hieu`, `title`, `loai_van_ban`, `ngay_ban_hanh`, `co_quan_ban_hanh`, `nguoi_ky`

### 2.2 File `content.csv`
- **Số dòng (Row count)**: 15 dòng
- **Số cột (Columns)**: 2 cột: `id`, `content_html`
- **Encoding**: `utf-8-sig`
- **Số dòng trùng lặp (Duplicates)**: 0
- **Số lượng Giá trị khuyết thiếu (Null counts)**: 0 null ở tất cả các cột
- **Khóa có thể sử dụng (Usable Keys)**: `id` (Foreign Key liên kết 1:1 với `metadata.csv`)
- **Trường text phù hợp cho Retrieval**: `content_html` (cần làm sạch thẻ HTML sang text thô để chunking & tạo vector embedding / BM25)
- **Metadata phù hợp cho Citation**: `id` (làm tham chiếu liên kết sang thông tin trích dẫn ở `metadata.csv`)

### 2.3 File `relationships.csv`
- **Số dòng (Row count)**: 8 dòng
- **Số cột (Columns)**: 4 cột: `doc_id`, `other_doc_id`, `relationship`, `relationship_type`
- **Encoding**: `utf-8-sig`
- **Số dòng trùng lặp (Duplicates)**: 0
- **Số lượng Giá trị khuyết thiếu (Null counts)**: 0 null ở tất cả các cột
- **Khóa có thể sử dụng (Usable Keys)**: Bối cảnh quan hệ 2 chiều (`doc_id`, `other_doc_id`, `relationship_type`) tham chiếu `id` văn bản
- **Trường text phù hợp cho Retrieval**: `relationship` (mô tả dạng văn bản tự nhiên như "Sửa đổi, bổ sung"), `relationship_type` (nhãn định danh chuẩn hóa như `SUA_DOI_BO_SUNG`)
- **Metadata phù hợp cho Citation**: `relationship`, `relationship_type`, `doc_id`, `other_doc_id` (dùng cho 1-hop / 2-hop Knowledge Graph reasoning)

---

## 3. KIỂM TRA CODE HIỆN CÓ VÀ RỦI RO PHÁ DỮ LIỆU

### 3.1 Hành vi Đọc / Ghi của Code hiện tại
- **File `src/secure_retriever.py`**:
  - Đọc: `buoi_14/data/processed/chunks_secure.csv`
  - Ghi: Không ghi file.
- **File `scripts/evaluate_rag_pipeline.py`**:
  - Đọc: `buoi_14/data/processed/chunks_secure.csv`, `buoi_14/.env`
  - Ghi: `buoi_14/data/eval/qa_dataset.csv`, `buoi_14/data/eval/evaluation_results.csv`, `buoi_14/outputs/ragas_evaluation_report.md`

### 3.2 Kiểm tra Bảo mật và Đường dẫn
- **Hard-code path / Password**:
  - Không có hard-code mật khẩu hay API Key trực tiếp trong nguồn (Key được load an toàn qua `dotenv` từ file `buoi_14/.env`).
  - Đường dẫn file xử lý linh hoạt qua thư mục `BUOI_14_DIR` tương đối.

### 3.3 Rà soát Lệnh phá dữ liệu (Destructive Commands Scan)
- `os.remove`: **0 phát hiện**
- `shutil.rmtree`: **0 phát hiện**
- `open(..., "w")`: **1 phát hiện** (Chỉ dùng để ghi file báo cáo Markdown `buoi_14/outputs/ragas_evaluation_report.md`)
- `DELETE` / `DROP` / `DETACH DELETE`: **0 phát hiện**

**Kết luận**: Không có lệnh nguy hiểm gây mất hoặc đè dữ liệu gốc. Dữ liệu nguồn trong `kb+hops/` an toàn tuyệt đối.

---

## 4. KIỂM TRA MÔI TRƯỜNG THI CÔNG

- **Working Directory**: `c:\Users\quann\agribank-rag\Rag_thuchanh\RAG\graph_rag_labs\buoi_14`
- **Python**: Python 3.14.6
- **Virtual Environment**: `.venv` hoạt động ổn định và sẵn sàng.
- **Thư viện Pandas**: `import pandas as pd` hoàn toàn thành công, sẵn sàng xử lý dữ liệu.

---

## 5. KẾT LUẬN & SẮP TỚI

Hệ thống đã sẵn sàng cho bước tiếp theo. Chưa thực hiện tạo Knowledge Graph hay xây dựng bộ truy vấn Hybrid Retrieval ở bước này.
