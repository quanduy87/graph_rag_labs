# Báo cáo Kiểm tra và Tích hợp Knowledge Graph vào Compliance Gap Checker (Buổi 17)

## 1. Tổng quan Đánh giá Knowledge Graph

- **Địa chỉ Neo4j:** `bolt://localhost:7687`
- **Kết quả kết nối Neo4j:** Ngoại tuyến (Offline / Service connection refused).
- **Kiểm tra File Quan hệ CSV:** Không tìm thấy các cạnh quan hệ đối ứng liên kết trực tiếp giữa văn bản NHNN và quy định nội bộ Agribank.
- **Nguyên tắc áp dụng:** Tuân thủ nguyên tắc "Không tự tạo edge giả lập".

---

## 2. Đánh giá Vai trò của Knowledge Graph đối với Compliance Gap Analysis

1. **Cấu trúc Quan hệ (Relationship Types):**
   - Các quan hệ nội tại của văn bản (vd: `CONTAINS`, `NEXT`, `BELONGS_TO`) chỉ giúp duyệt cấu trúc cây của cùng 1 văn bản (Chương $ightarrow$ Mục $ightarrow$ Điều).
   - Các quan hệ này **không trực tiếp giúp ghép cặp (matching)** giữa một điều khoản bên ngoài của NHNN với một điều khoản quy định nội bộ Agribank nếu không có cạnh liên kết chuyên biệt (`MAPS_TO` / `COMPLIES_WITH`).
2. **Cơ chế Khai thác Tìm kiếm Thay thế (Primary Search Mechanism):**
   - Sử dụng **Hybrid Search (BM25 + Dense RRF)** kết hợp **Cross-Encoder Rerank** trên tập dữ liệu đã chuẩn hóa `chunks_combined_secure.csv`.
   - Cơ chế này cho phép tìm kiếm ngữ nghĩa chính xác các điều khoản nội bộ tương ứng với từng yêu cầu tuân thủ NHNN dựa trên nội dung thực tế.

---

## 3. Kết luận Tích hợp Graph

Do dịch vụ Neo4j hiện tại không sẵn sàng và không có sẵn các cạnh liên kết thực tế giữa các văn bản hai phía, hệ thống sẽ duy trì cơ chế tìm kiếm ứng viên bằng **Hybrid + Rerank** với bảo mật RBAC.

GRAPH USED: NO
REASON: Neo4j instance offline and no pre-existing document-to-policy compliance mapping edges found in active corpus.
