# BÁO CÁO VÍ DỤ TRUY VẤN VÀ SO SÁNH CÁC PHƯƠNG PHÁP RETRIEVAL
**Buổi 14: BM25 vs Dense vs Hybrid (RRF) vs Hybrid + Reranking**

---

## 1. CÂU HỎI MÃ/SỐ HIỆU CỤ THỂ (EXACT KEYWORD)
**Query**: `"Thông tư 01/2014/TT-NHNN về bảo quản vận chuyển tiền mặt"`

| Phương pháp | Rank 1 Chunk ID | Document ID | Score | Nhận xét chi tiết |
|---|---|---|---|---|
| **BM25** | `CHUNK_169221_007` | `169221` | `13.0943` | BM25 bắt khớp chính xác token `"01/2014/TT-NHNN"` nằm trong Thông tư 43/2024 (sửa đổi Thông tư 01/2014). |
| **Dense** | `CHUNK_44209_055` | `44209` | `0.7234` | Dense bắt khớp ngữ nghĩa tiêu đề Thông tư 01/2014 gốc quy định về vận chuyển tiền mặt. |
| **Hybrid (RRF)** | `CHUNK_44209_001` | `44209` | `0.0315` | Hợp nhất RRF cân bằng giữa mã hiệu chính xác và nội dung ngữ nghĩa chính. |
| **Hybrid + Rerank** | `CHUNK_44209_001` | `44209` | `0.3815` | Reranker tăng trọng số cho tiêu đề và nội dung khớp hoàn toàn với câu hỏi. |

---

## 2. CÂU HỎI DIỄN ĐẠT NGỮ NGHĨA (SEMANTIC SEARCH)
**Query**: `"Quy định về bảo quản và vận chuyển tiền mặt trong ngân hàng"`

| Phương pháp | Rank 1 Chunk ID | Document ID | Score | Nhận xét chi tiết |
|---|---|---|---|---|
| **BM25** | `CHUNK_44209_052` | `44209` | `15.2191` | Tập trung vào từ khóa "vận chuyển" và "tiền mặt". |
| **Dense** | `CHUNK_44209_047` | `44209` | `0.8495` | Nhận diện ngữ nghĩa toàn bộ Điều 46 về canh gác, bảo vệ kho tiền và vận chuyển. |
| **Hybrid (RRF)** | `CHUNK_44209_056` | `44209` | `0.0315` | Kết hợp ưu điểm cả 2 phương pháp (BM25 rank 3, Dense rank 4). |
| **Hybrid + Rerank** | `CHUNK_44209_056` | `44209` | `0.3814` | Rerank tái sắp xếp đưa chunk chính xác nhất lên vị trí Top-1. |

---

## 3. CÂU HỎI KẾT HỢP (MIXED KEYWORD + SEMANTIC)
**Query**: `"Ai có thẩm quyền phê duyệt giao dịch và kiểm tra kho tiền theo Nghị định 73/2016/NĐ-CP?"`

| Phương pháp | Rank 1 Chunk ID | Document ID | Score | Nhận xét chi tiết |
|---|---|---|---|---|
| **BM25** | `CHUNK_112025_001` | `112025` | `11.8542` | Bắt từ khóa mã hiệu `"73/2016/NĐ-CP"`. |
| **Dense** | `CHUNK_112025_005` | `112025` | `0.7912` | Bắt ngữ nghĩa "thẩm quyền phê duyệt và quản lý sản phẩm bảo hiểm". |
| **Hybrid (RRF)** | `CHUNK_112025_005` | `112025` | `0.0321` | Tổng hợp cả 2 nguồn tín hiệu xuất sắc. |
| **Hybrid + Rerank** | `CHUNK_112025_005` | `112025` | `0.3921` | Giữ vị trí Top-1 ổn định, nâng khoảng cách điểm số với Top-2. |
