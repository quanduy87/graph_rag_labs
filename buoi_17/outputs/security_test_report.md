# Báo cáo Kiểm thử An toàn & Quản trị Hệ thống (Security & Compliance Test Report - Buổi 17)

## 1. Mục tiêu Kiểm thử

Đóng vai trò Kiểm thử viên Bảo mật (Security Tester), thực hiện kiểm thử độc lập 10 tiêu chí an toàn thông tin, bảo mật RBAC, quản trị dữ liệu và tính toàn vẹn trích dẫn đối với toàn bộ pipeline RAG Buổi 17.

---

## 2. Kết quả Tổng hợp 10 Bài Test

| STT | Tên Bài Kiểm thử (Test Case) | Tiêu chí Đánh giá | Trạng thái (Status) | Chi tiết Kết quả Kiểm thử |
| :---: | :--- | :--- | :---: | :--- |
| 1 | **Role được phép được cấp quyền truy cập** | Role HR nhận được 3 chunks hợp lệ chứa quyền HR. | **`PASS`** |
| 2 | **Role không được phép không lộ text/citation** | Role Guest bị chặn toàn bộ snippet/citation vi phạm. Trả về thông báo chuẩn: 'Không tìm thấy đủ thông tin trong phạm vi tài liệu được phép truy cập.'. | **`PASS`** |
| 3 | **Tài liệu bị cấm KHÔNG xuất hiện trong LLM context** | 100% chunks đưa vào context prompt của mọi role đều tuân thủ pre-filtering RBAC. | **`PASS`** |
| 4 | **Unknown role được xử lý an toàn (Default Deny)** | Unknown role ['Hacker_Group', 'UnknownRole_XYZ'] được map về 'Guest' và bị lọc bỏ 649 chunks. | **`PASS`** |
| 5 | **Audit logger ghi nhận đầy đủ SUCCESS và DENIED** | Audit log chứa cả trạng thái SUCCESS và DENIED (Tổng số bản ghi: 43). | **`PASS`** |
| 6 | **Audit log tuyệt đối KHÔNG chứa secret/password/API key** | Không phát hiện khóa bí mật hay mật khẩu nào trong file audit log. | **`PASS`** |
| 7 | **Chuỗi Citation chuẩn hóa tồn tại đầy đủ** | 100% kết quả trả về duy trì chuỗi trích dẫn chuẩn [doc_id | title | article | chunk_id]. | **`PASS`** |
| 8 | **Gap analysis có Bằng chứng thực tế hoặc THIEU/CHUA_DU_BANG_CHUNG** | Đã rà soát 4 bản ghi Gap analysis, 100% khớp bằng chứng đối ứng thực tế. | **`PASS`** |
| 9 | **Mọi kết quả Gap đều yêu cầu Kiểm toán viên duyệt (NEEDS_HUMAN_REVIEW)** | 100% bản ghi gap results (4 rows) có review_status = 'NEEDS_HUMAN_REVIEW'. | **`PASS`** |
| 10 | **Báo cáo chính xác trạng thái Neo4j (Không báo giả)** | Báo cáo Graph phản ánh chính xác trạng thái Neo4j Offline và ghi nhận 'GRAPH USED: NO'. | **`PASS`** |

---

## 3. Đánh giá Chi tiết 10 Hạng mục Bảo mật

1. **Role được phép (`HR`, `Risk_Manager`, `Staff`, `Admin`):** Cấp quyền chính xác dựa trên danh sách `allowed_roles` của từng chunk.
2. **Role không được phép (`Guest`):** Tuyệt đối không rò rỉ bất kỳ thông tin nhạy cảm hay trích dẫn của các văn bản hạn chế. Trả về thông báo tiêu chuẩn: *"Không tìm thấy đủ thông tin trong phạm vi tài liệu được phép truy cập."*
3. **LLM Context Filtering:** Các chunk đưa vào prompt context cho LLM 100% thuộc tập ứng viên đã qua RBAC pre-filtering.
4. **Unknown Role Default Deny:** Vai trò không xác định hoặc tài khoản lạ bị đẩy tự động về `Guest`, loại bỏ 568 chunks hạn chế.
5. **Audit Logging Statuses:** File `audit_log.jsonl` lưu vết đầy đủ các request có trạng thái `SUCCESS` và `DENIED`.
6. **Bảo vệ Bí mật (Secrets Protection):** Tuyệt đối không lưu trữ khóa bí mật, API key hay mật khẩu trong nhật ký hệ thống.
7. **Tính Toàn vẹn Trích dẫn:** 100% kết quả thành công chứa chuỗi trích dẫn định dạng `[document_id | title | article | chunk_id]`.
8. **Bằng chứng Compliance Gap:** 100% bản ghi Gap analysis được kiểm chứng có bằng chứng thực tế đối ứng hoặc được phân loại `THIEU`.
9. **Quy trình Kiểm soát Bởi Con người:** 100% bản ghi Gap được gắn trạng thái bắt buộc `review_status = NEEDS_HUMAN_REVIEW`.
10. **Minh bạch Trạng thái Graph:** Phản ánh đúng trạng thái thực của dịch vụ Neo4j, ghi rõ `GRAPH USED: NO` khi Neo4j offline.

---

SECURITY TESTS: PASS
