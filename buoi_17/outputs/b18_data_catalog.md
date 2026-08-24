# BÁO CÁO CATALOGING DỮ LIỆU BUỔI 18
## AI Compliance Checker & AI Audit Checklist Generator

### 1. Tổng quan Bộ Dữ liệu
- **Tổng số tệp dữ liệu nguồn:** 2 tệp (`agribank_internal_policies.csv` & `chunks_combined_secure.csv`)
- **Tổng số Văn bản Quy định Nội bộ Agribank:** 10 văn bản
- **Tổng số Văn bản Pháp lý (NHNN / Nhà nước):** 15 văn bản
- **Tổng số Chunks trong bộ dữ liệu:** 835 chunks

### 2. Danh mục Văn bản Nội bộ Agribank
| STT | Số Ký Hiệu | Loại Văn Bản | Cơ Quan Ban Hành | Tên Văn Bản | Miền Nghiệp Vụ (Domain) | Số Chunks | Quyền Truy Cập (Allowed Roles) |
|---|---|---|---|---|---|---|---|
| 1 | `100/QĐ-NHNO-AT` | Quy định nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | Quy định nội bộ số 100/QĐ-NHNO-AT về Giao nhận, bảo quản, vận chuyển tiền mặt và tài sản quý Agribank | **An toàn kho quỹ & Tiền mặt** | 8 | `["Admin", "Risk_Manager", "Staff"]` |
| 2 | `180/QĐ-NHNO-BH` | Quy định nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | Quy định nội bộ số 180/QĐ-NHNO-BH về Mua bảo hiểm rủi ro nghiệp vụ và tài sản Agribank | **CAR & Quản lý rủi ro** | 4 | `["Admin", "Risk_Manager", "Staff"]` |
| 3 | `250/QĐ-NHNO-QLRR` | Quy định nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | Quy định nội bộ số 250/QĐ-NHNO-QLRR về Quản lý tỷ lệ an toàn vốn và định mức rủi ro Agribank | **CAR & Quản lý rủi ro** | 6 | `["Admin", "Risk_Manager"]` |
| 4 | `315/QC-NHNO-TD` | Quy chế nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | Quy chế tín dụng nội bộ số 315/QC-NHNO-TD về Phán quyết và Phân cấp ủy quyền cho vay tại Agribank | **Tín dụng & Phê duyệt** | 6 | `["Admin", "Risk_Manager", "Staff"]` |
| 5 | `390/QĐ-NHNO-XLN` | Quy định nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | Quy định nội bộ số 390/QĐ-NHNO-XLN về Phân loại nợ và Xử lý nợ xấu tại Agribank | **Phân loại nợ & Xử lý nợ xấu** | 4 | `["Admin", "Risk_Manager"]` |
| 6 | `410/QĐ-NHNO-TTNH` | Quy định nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | Quy định nội bộ số 410/QĐ-NHNO-TTNH về Quản lý trạng thái ngoại tệ và giao dịch ngoại hối Agribank | **Ngoại tệ & Kinh doanh ngoại hối** | 4 | `["Admin", "Risk_Manager"]` |
| 7 | `520/QC-NHNO-MANGLUOI` | Quy chế nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | Quy chế số 520/QC-NHNO-MANGLUOI về Mở rộng mạng lưới chi nhánh và phòng giao dịch Agribank | **Mạng lưới & Chi nhánh** | 4 | `["Admin", "Risk_Manager", "Staff"], ["Admin", "Risk_Manager"]` |
| 8 | `600/QC-NHNO-CNTT` | Quy chế nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | Quy chế bảo mật CNTT số 600/QC-NHNO-CNTT về An toàn thông tin và Quản trị dữ liệu AI Agribank | **CNTT, An toàn thông tin & AI** | 4 | `["Admin", "Risk_Manager"]` |
| 9 | `720/QC-NHNO-TC` | Quy chế nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | Quy chế tài chính số 720/QC-NHNO-TC về Chế độ chi tiêu và mua sắm tài sản nội bộ Agribank | **Tài chính, Mua sắm & Chi tiêu** | 4 | `["Admin", "Risk_Manager", "Staff"], ["Admin", "Risk_Manager"]` |
| 10 | `88/QĐ-NHNO-NS` | Quy định nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | Quy định nội bộ số 88/QĐ-NHNO-NS về Quy hoạch, bổ nhiệm và quản lý nhân sự Agribank | **Quản trị nhân sự & Bổ nhiệm** | 4 | `["Admin", "HR"]` |

### 3. Phân loại theo Miền Nghiệp vụ (Domains)
Tổng số Domain phát hiện được trong văn bản nội bộ: **9 domains**

| STT | Miền Nghiệp Vụ (Domain) | Số Văn Bản | Số Chunks | Danh Sách Số Ký Hiệu Văn Bản Nội Bộ |
|---|---|---|---|---|
| 1 | **An toàn kho quỹ & Tiền mặt** | 1 | 8 | `100/QĐ-NHNO-AT` |
| 2 | **CAR & Quản lý rủi ro** | 2 | 10 | `250/QĐ-NHNO-QLRR`, `180/QĐ-NHNO-BH` |
| 3 | **Tín dụng & Phê duyệt** | 1 | 6 | `315/QC-NHNO-TD` |
| 4 | **Ngoại tệ & Kinh doanh ngoại hối** | 1 | 4 | `410/QĐ-NHNO-TTNH` |
| 5 | **Mạng lưới & Chi nhánh** | 1 | 4 | `520/QC-NHNO-MANGLUOI` |
| 6 | **CNTT, An toàn thông tin & AI** | 1 | 4 | `600/QC-NHNO-CNTT` |
| 7 | **Quản trị nhân sự & Bổ nhiệm** | 1 | 4 | `88/QĐ-NHNO-NS` |
| 8 | **Tài chính, Mua sắm & Chi tiêu** | 1 | 4 | `720/QC-NHNO-TC` |
| 9 | **Phân loại nợ & Xử lý nợ xấu** | 1 | 4 | `390/QĐ-NHNO-XLN` |

### 4. Kiểm tra Tính Đầy đủ của Metadata (`article`, `citation`, `allowed_roles`)

#### 4.1. Đối với Tập Quy định Nội bộ Agribank:
- **Trường Điều/Khoản (`article`):** 48/48 (100.0%)
- **Trường Trích dẫn (`citation`):** 48/48 (100.0%)
- **Trường Phân quyền (`allowed_roles`):** 48/48 (100.0%)

#### 4.2. Đối với Tập Dữ liệu Kết hợp Combined Secure:
- **Trường Điều/Khoản (`article`):** 835/835 (100.0%)
- **Trường Trích dẫn (`citation`):** 835/835 (100.0%)
- **Trường Phân quyền (`allowed_roles`):** 835/835 (100.0%)

### 5. Đánh giá Tính Sẵn sàng cho UC3 & UC4
- **Use Case 3 (AI Compliance Checker):** Tất cả các văn bản nội bộ đều có đầy đủ `so_ky_hieu`, `article`, và `citation` chính xác đến từng Điều/Khoản, đảm bảo LLM trích xuất mâu thuẫn chính xác.
- **Use Case 4 (AI Audit Checklist Generator):** Phân loại Domain rõ ràng, phân quyền RBAC (`allowed_roles`) 100% đầy đủ giúp filter phạm vi kiểm toán an toàn.

---
DATA CATALOGING: PASS
DOMAINS DETECTED: 9
READY FOR UC3 & UC4: YES