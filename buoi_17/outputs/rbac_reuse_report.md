# Báo cáo Kiểm tra và Tái sử dụng RBAC (RBAC Reuse Report)

## 1. Thống kê và Kiểm tra Dữ liệu `allowed_roles`

Dữ liệu đầu vào: `../buoi_16/data/processed/chunks_secure.csv` (Giữ nguyên trạng, không chỉnh sửa).

- **Tổng số chunks:** `792`
- **Danh sách các Role trong hệ thống:** `Admin, HR, Risk_Manager, Staff, Guest`
- **Số lượng chunk được phép truy cập theo từng Role:**
  - **Admin:** `792` / 792 chunks (100.00%)
  - **Staff:** `764` / 792 chunks (96.46%)
  - **HR:** `565` / 792 chunks (71.34%)
  - **Risk_Manager:** `451` / 792 chunks (56.94%)
  - **Guest:** `224` / 792 chunks (28.28%)

- **Số lượng chunk mở cho nhiều Role (Multi-role chunks):** `792` / 792 chunks (100.00%)
- **Số lượng chunk bị hạn chế quyền (< 5 roles):** `568` / 792 chunks (71.72%)
- **Định dạng `allowed_roles`:** Định dạng chuỗi chuẩn phân cách bằng dấu phẩy (vd: `Admin,HR,Staff`), parsing ổn định 100% (Số dòng lỗi parse: `0`).
- **Xử lý Unknown Role (Role không xác định/Hacker):**
  - Hàm `validate_roles()` kiểm tra vai trò người dùng. Nếu gặp role nằm ngoài `SYSTEM_ROLES` (vd: `UnknownRole`, `Hacker`), hệ thống tự động đưa về role an toàn mặc định là `Guest`.
  - Khi thực hiện truy xuất, `Guest` chỉ tiếp cận được 224 chunks công khai. Các chunk bị hạn chế (568 chunks) đều bị loại bỏ hoàn toàn (Cơ chế Default Deny).

---

## 2. Kiểm tra `SecureRetriever` của Buổi 16

- **Đọc cột `allowed_roles`:** `SecureRetriever` tự động nạp cột `allowed_roles` từ CSV nguồn và kiểm tra quyền qua phương thức `check_permission()`.
- **Lọc trước Retrieval/Context (Pre-filtering):** `SecureRetriever` gọi `filter_by_role()` ở bước khởi tạo tập ứng viên trong mọi thuật toán tìm kiếm (`search_bm25`, `search_dense`, `search_hybrid`, `retrieve`).
- **Bảo mật Context:** Các chunk không có quyền truy cập bị LOẠI BỎ hoàn toàn TRƯỚC KHI tính toán điểm tìm kiếm (RRF/Rerank) và KHÔNG BAO GIỜ xuất hiện trong context đưa vào LLM.

---

## 3. Thử nghiệm Truy xuất Thực tế trên 5 Roles

- **Query thử nghiệm:** `Quy định về bảo mật thông tin, an toàn hệ thống và tuyển dụng nhân sự`
- **Phương pháp truy xuất:** `Hybrid + Rerank` (`top_k=5`)

### Role: **Admin**
- **Số chunk có quyền truy cập (Authorized):** `792`
- **Số chunk bị lọc bỏ (Filtered Out):** `0`
- **Số chunk kết quả trả về:** `5`
- **Danh sách Top 5 Chunks trả về:**
  - **Rank 1:** `chunk_id`: `CHUNK_168220_024` | **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | **Allowed Roles:** `Admin,HR,Staff` | **Score:** `0.433631`
  - **Rank 2:** `chunk_id`: `CHUNK_168220_023` | **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | **Allowed Roles:** `Admin,Risk_Manager,Staff` | **Score:** `0.410721`
  - **Rank 3:** `chunk_id`: `CHUNK_177271_009` | **Title:** Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | **Allowed Roles:** `Admin,HR,Staff` | **Score:** `0.400132`
  - **Rank 4:** `chunk_id`: `CHUNK_117310_005` | **Title:** Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | **Allowed Roles:** `Admin,Risk_Manager,Staff` | **Score:** `0.391009`
  - **Rank 5:** `chunk_id`: `CHUNK_173695_012` | **Title:** Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | **Allowed Roles:** `Admin,HR,Staff` | **Score:** `0.371288`

### Role: **HR**
- **Số chunk có quyền truy cập (Authorized):** `565`
- **Số chunk bị lọc bỏ (Filtered Out):** `227`
- **Số chunk kết quả trả về:** `5`
- **Danh sách Top 5 Chunks trả về:**
  - **Rank 1:** `chunk_id`: `CHUNK_168220_018` | **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | **Allowed Roles:** `Admin,HR,Staff` | **Score:** `0.454611`
  - **Rank 2:** `chunk_id`: `CHUNK_168220_024` | **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | **Allowed Roles:** `Admin,HR,Staff` | **Score:** `0.434061`
  - **Rank 3:** `chunk_id`: `CHUNK_177271_009` | **Title:** Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | **Allowed Roles:** `Admin,HR,Staff` | **Score:** `0.399482`
  - **Rank 4:** `chunk_id`: `CHUNK_173695_012` | **Title:** Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | **Allowed Roles:** `Admin,HR,Staff` | **Score:** `0.371762`
  - **Rank 5:** `chunk_id`: `CHUNK_173695_015` | **Title:** Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | **Allowed Roles:** `Admin,HR,Staff` | **Score:** `0.371693`

### Role: **Risk_Manager**
- **Số chunk có quyền truy cập (Authorized):** `451`
- **Số chunk bị lọc bỏ (Filtered Out):** `341`
- **Số chunk kết quả trả về:** `5`
- **Danh sách Top 5 Chunks trả về:**
  - **Rank 1:** `chunk_id`: `CHUNK_168220_034` | **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | **Allowed Roles:** `Admin,Risk_Manager,Staff` | **Score:** `0.412624`
  - **Rank 2:** `chunk_id`: `CHUNK_168220_023` | **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | **Allowed Roles:** `Admin,Risk_Manager,Staff` | **Score:** `0.412624`
  - **Rank 3:** `chunk_id`: `CHUNK_117310_005` | **Title:** Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | **Allowed Roles:** `Admin,Risk_Manager,Staff` | **Score:** `0.391394`
  - **Rank 4:** `chunk_id`: `CHUNK_168220_031` | **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | **Allowed Roles:** `Admin,Risk_Manager,Staff` | **Score:** `0.388575`
  - **Rank 5:** `chunk_id`: `CHUNK_168220_032` | **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | **Allowed Roles:** `Admin,Risk_Manager,Staff` | **Score:** `0.388007`

### Role: **Staff**
- **Số chunk có quyền truy cập (Authorized):** `764`
- **Số chunk bị lọc bỏ (Filtered Out):** `28`
- **Số chunk kết quả trả về:** `5`
- **Danh sách Top 5 Chunks trả về:**
  - **Rank 1:** `chunk_id`: `CHUNK_168220_024` | **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | **Allowed Roles:** `Admin,HR,Staff` | **Score:** `0.434039`
  - **Rank 2:** `chunk_id`: `CHUNK_168220_023` | **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | **Allowed Roles:** `Admin,Risk_Manager,Staff` | **Score:** `0.411117`
  - **Rank 3:** `chunk_id`: `CHUNK_177271_009` | **Title:** Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | **Allowed Roles:** `Admin,HR,Staff` | **Score:** `0.39988`
  - **Rank 4:** `chunk_id`: `CHUNK_117310_005` | **Title:** Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | **Allowed Roles:** `Admin,Risk_Manager,Staff` | **Score:** `0.39066`
  - **Rank 5:** `chunk_id`: `CHUNK_173695_012` | **Title:** Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | **Allowed Roles:** `Admin,HR,Staff` | **Score:** `0.3718`

### Role: **Guest**
- **Số chunk có quyền truy cập (Authorized):** `224`
- **Số chunk bị lọc bỏ (Filtered Out):** `568`
- **Số chunk kết quả trả về:** `5`
- **Danh sách Top 5 Chunks trả về:**
  - **Rank 1:** `chunk_id`: `CHUNK_117310_021` | **Title:** Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | **Allowed Roles:** `Admin,HR,Risk_Manager,Staff,Guest` | **Score:** `0.325636`
  - **Rank 2:** `chunk_id`: `CHUNK_44209_043` | **Title:** Thông tư số 01/2014/TT-NHNN Quy định về giao nhận, bảo quản, vận chuyển tiền mặt, tài sản quý, giấy tờ có giá | **Allowed Roles:** `Admin,HR,Risk_Manager,Staff,Guest` | **Score:** `0.303373`
  - **Rank 3:** `chunk_id`: `CHUNK_25692_065` | **Title:** Ngân hàng Nhà nước Việt Nam | **Allowed Roles:** `Admin,HR,Risk_Manager,Staff,Guest` | **Score:** `0.278761`
  - **Rank 4:** `chunk_id`: `CHUNK_44209_036` | **Title:** Thông tư số 01/2014/TT-NHNN Quy định về giao nhận, bảo quản, vận chuyển tiền mặt, tài sản quý, giấy tờ có giá | **Allowed Roles:** `Admin,HR,Risk_Manager,Staff,Guest` | **Score:** `0.258795`
  - **Rank 5:** `chunk_id`: `CHUNK_44209_052` | **Title:** Thông tư số 01/2014/TT-NHNN Quy định về giao nhận, bảo quản, vận chuyển tiền mặt, tài sản quý, giấy tờ có giá | **Allowed Roles:** `Admin,HR,Risk_Manager,Staff,Guest` | **Score:** `0.25832`

---

## 4. Đánh giá & Kết luận Tái sử dụng

- `SecureRetriever` của Buổi 16 đã thực hiện đúng hoàn toàn cơ chế lọc quyền RBAC trước retrieval, đảm bảo an toàn context và xử lý vai trò không xác định một cách an toàn.
- Giữ nguyên trạng code của `buoi_16/src/secure_retriever.py`, không cần tạo thêm adapter do interface `retrieve(query, user_roles, top_k, method)` đã tương thích 100%.

RBAC REUSED: YES
FILTER BEFORE RETRIEVAL: PASS
UNKNOWN ROLE DEFAULT DENY: PASS
