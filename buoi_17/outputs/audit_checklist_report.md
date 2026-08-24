# BÁO CÁO KẾT QUẢ AI AUDIT CHECKLIST GENERATOR (UC4)
## Bản Nháp Checklist Kiểm Toán Rủi Ro Theo Phạm Vi (Domain & Unit Scoped)

### 1. Tổng quan Sinh Checklist
- **Tổng số Domain kiểm thử:** 2 miền nghiệp vụ
- **Tổng số Đầu mục Kiểm tra (Checklist Items Created):** 8 mục
- **Gắn Trích dẫn Gốc (Citations Attached):** YES (100% các mục đều kèm Citation Điều/Khoản gốc)
- **Cơ chế An toàn (Human Review Guardrail):** 100% mục kiểm tra gán cờ `NEEDS_HUMAN_REVIEW` bắt buộc Kiểm toán viên duyệt trước khi ban hành.

### 2. Danh mục Checklist Kiểm toán Rủi ro theo Domain & Unit
| STT | Mã Mục (Item ID) | Miền Nghiệp Vụ (Domain) | Phạm Vi Áp Dụng (Unit) | Câu Hỏi Kiểm Toán | Mức Độ Rủi Ro | Citation Văn Bản Gốc | Trạng Thái Review |
|---|---|---|---|---|---|---|---|
| 1 | `CHK_KHO_01` | **An toàn Kho quỹ & Vận chuyển** | Chi nhánh loại I / Phòng Giao dịch | Ban Quản lý kho tiền có tuân thủ quy định mở cửa gian kho tiền luôn phải có mặt đầy đủ 3 thành viên bắt buộc (Giám đốc hoặc Phó Giám đốc ủy quyền, Kế toán trưởng hoặc Phụ trách kế toán, và Thủ kho tiền) hay không? | **HIGH** | `[100/QĐ-NHNO-AT - Quy định nội bộ số 100/QĐ-NHNO-AT | Điều 30 | doc_agr_at01_04]` | `NEEDS_HUMAN_REVIEW` |
| 2 | `CHK_KHO_02` | **An toàn Kho quỹ & Vận chuyển** | Chi nhánh loại I / Phòng Giao dịch | Cán bộ công nhân viên chi nhánh/phòng giao dịch có tuân thủ tuyệt đối quy định cấm mang chìa khóa kho tiền ra khỏi trụ sở làm việc hay không? | **HIGH** | `[100/QĐ-NHNO-AT - Quy định nội bộ số 100/QĐ-NHNO-AT | Điều 1 | doc_agr_at01_01]` | `NEEDS_HUMAN_REVIEW` |
| 3 | `CHK_KHO_03` | **An toàn Kho quỹ & Vận chuyển** | Chi nhánh loại I / Phòng Giao dịch | Khi vận chuyển tiền mặt từ 3 tỷ đồng trở lên hoặc di chuyển liên tỉnh, đơn vị có bố trí xe ô tô bọc thép chuyên dùng, 02 bảo vệ chuyên trách có công cụ hỗ trợ và đảm bảo hạn mức không quá 50 tỷ đồng/chuyến hay không? | **HIGH** | `[100/QĐ-NHNO-AT - Quy định nội bộ số 100/QĐ-NHNO-AT | Điều 12 | doc_agr_at01_02]` | `NEEDS_HUMAN_REVIEW` |
| 4 | `CHK_KHO_04` | **An toàn Kho quỹ & Vận chuyển** | Chi nhánh loại I / Phòng Giao dịch | Quy trình kiểm đếm, phân loại tiền có được thực hiện dưới camera giám sát 24/7 và tiền nghi giả có được lập biên bản thu giữ, niêm phong trong ngày, báo cáo NHNN chi nhánh sở tại theo đúng quy định không? | **MEDIUM** | `[100/QĐ-NHNO-AT - Quy định nội bộ số 100/QĐ-NHNO-AT | Điều 25 | doc_agr_at01_03]` | `NEEDS_HUMAN_REVIEW` |
| 5 | `CHK_CNTT_01` | **Bảo mật CNTT & AI** | Khối CNTT & Trung tâm Dữ liệu | Hệ thống RAG và các ứng dụng AI tra cứu quy định tại Agribank đã tuân thủ chính sách bảo mật dữ liệu theo cấp độ 3 An toàn thông tin, đồng thời thực hiện mã hóa AES-128/Fernet at-rest cho toàn bộ dữ liệu nhạy cảm lưu trữ hay chưa? | **HIGH** | `[600/QC-NHNO-CNTT - Quy chế bảo mật CNTT số 600/QC-NHNO-CNTT | Điều 9 | doc_agr_it07_01]` | `NEEDS_HUMAN_REVIEW` |
| 6 | `CHK_CNTT_02` | **Bảo mật CNTT & AI** | Khối CNTT & Trung tâm Dữ liệu | Nhật ký hệ thống (Audit Trail) của ứng dụng RAG Agribank có ghi nhận đầy đủ các trường thông tin (timestamp, user_id, user_role, query, access decision, candidate filtered), lưu dưới định dạng JSON Lines và bảo đảm thời hạn lưu vết tối thiểu 12 tháng không? | **HIGH** | `[600/QC-NHNO-CNTT - Quy chế bảo mật CNTT số 600/QC-NHNO-CNTT | Điều 16 | doc_agr_it07_02]` | `NEEDS_HUMAN_REVIEW` |
| 7 | `CHK_CNTT_03` | **Bảo mật CNTT & AI** | Khối CNTT & Trung tâm Dữ liệu | Hệ thống công nghệ thông tin được quy hoạch và triển khai có bảo đảm an toàn, bảo mật thông tin, đáp ứng khả năng hỗ trợ hoạt động nghiệp vụ, quản trị và các yêu cầu báo cáo, thống kê theo quy định hay không? | **MEDIUM** | `[01/2025/TT-NHNN - Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 8. Hồ sơ đề nghị cấp Giấy phép lần đầu | doc_177271_điều_8__hồ_sơ_đề_nghị_cấp_giấy_phép_lần_đầu_8]` | `NEEDS_HUMAN_REVIEW` |
| 8 | `CHK_CNTT_04` | **Bảo mật CNTT & AI** | Khối CNTT & Trung tâm Dữ liệu | Cơ sở dữ liệu lưu trữ trên các hệ thống công nghệ thông tin có được duy trì hoạt động liên tục, ổn định, thông suốt, thể hiện lịch sử các lần cập nhật/chỉnh sửa thông tin và được lưu trữ, bảo mật, bảo đảm an toàn thông tin theo đúng quy định không? | **MEDIUM** | `[46/2023/NĐ-CP - Nghị định số 46/2023/NĐ-CP Quy định chi tiết thi hành một số điều của Luật Kinh doanh bảo hiểm | Điều 6. Nguyên tắc xây dựng, quản lý, khai thác và sử dụng Cơ sở dữ liệu về hoạt động kinh doanh bảo hiểm | doc_163441_điều_6__nguyên_tắc_xây_dựng__quản_lý__khai_thác_và_sử_dụng_cơ_sở_dữ_liệu_về_hoạt_động_kinh_doanh_bảo_hiểm_6]` | `NEEDS_HUMAN_REVIEW` |

### 3. Chi tiết Phân tích Rủi ro & Trích dẫn Quy định Gốc
#### 3.1. [CHK_KHO_01] Domain: An toàn Kho quỹ & Vận chuyển (Chi nhánh loại I / Phòng Giao dịch)
- **Câu hỏi kiểm toán:** Ban Quản lý kho tiền có tuân thủ quy định mở cửa gian kho tiền luôn phải có mặt đầy đủ 3 thành viên bắt buộc (Giám đốc hoặc Phó Giám đốc ủy quyền, Kế toán trưởng hoặc Phụ trách kế toán, và Thủ kho tiền) hay không?
- **Rủi ro tiềm ẩn:** Mất an toàn kho tiền, rủi ro gian lận hoặc thất thoát tài sản do thiếu sự giám sát chéo giữa các thành viên Ban Quản lý kho tiền.
- **Mức độ Rủi ro (Risk Level):** `HIGH`
- **Trích dẫn văn bản gốc (Source Citation):** `[100/QĐ-NHNO-AT - Quy định nội bộ số 100/QĐ-NHNO-AT | Điều 30 | doc_agr_at01_04]`
- **Yêu cầu Kiểm toán viên:** Phê duyệt bản nháp trước khi đưa vào chương trình kiểm toán chính thức.

#### 3.2. [CHK_KHO_02] Domain: An toàn Kho quỹ & Vận chuyển (Chi nhánh loại I / Phòng Giao dịch)
- **Câu hỏi kiểm toán:** Cán bộ công nhân viên chi nhánh/phòng giao dịch có tuân thủ tuyệt đối quy định cấm mang chìa khóa kho tiền ra khỏi trụ sở làm việc hay không?
- **Rủi ro tiềm ẩn:** Mất an ninh kho tiền, rủi ro thất lạc, bị sao chép chìa khóa kho tiền khi mang ra ngoài trụ sở.
- **Mức độ Rủi ro (Risk Level):** `HIGH`
- **Trích dẫn văn bản gốc (Source Citation):** `[100/QĐ-NHNO-AT - Quy định nội bộ số 100/QĐ-NHNO-AT | Điều 1 | doc_agr_at01_01]`
- **Yêu cầu Kiểm toán viên:** Phê duyệt bản nháp trước khi đưa vào chương trình kiểm toán chính thức.

#### 3.3. [CHK_KHO_03] Domain: An toàn Kho quỹ & Vận chuyển (Chi nhánh loại I / Phòng Giao dịch)
- **Câu hỏi kiểm toán:** Khi vận chuyển tiền mặt từ 3 tỷ đồng trở lên hoặc di chuyển liên tỉnh, đơn vị có bố trí xe ô tô bọc thép chuyên dùng, 02 bảo vệ chuyên trách có công cụ hỗ trợ và đảm bảo hạn mức không quá 50 tỷ đồng/chuyến hay không?
- **Rủi ro tiềm ẩn:** Rủi ro bị cướp, thất thoát tiền mặt trên đường vận chuyển do không đủ điều kiện an ninh, phương tiện chuyên dùng hoặc chở quá hạn mức quy định.
- **Mức độ Rủi ro (Risk Level):** `HIGH`
- **Trích dẫn văn bản gốc (Source Citation):** `[100/QĐ-NHNO-AT - Quy định nội bộ số 100/QĐ-NHNO-AT | Điều 12 | doc_agr_at01_02]`
- **Yêu cầu Kiểm toán viên:** Phê duyệt bản nháp trước khi đưa vào chương trình kiểm toán chính thức.

#### 3.4. [CHK_KHO_04] Domain: An toàn Kho quỹ & Vận chuyển (Chi nhánh loại I / Phòng Giao dịch)
- **Câu hỏi kiểm toán:** Quy trình kiểm đếm, phân loại tiền có được thực hiện dưới camera giám sát 24/7 và tiền nghi giả có được lập biên bản thu giữ, niêm phong trong ngày, báo cáo NHNN chi nhánh sở tại theo đúng quy định không?
- **Rủi ro tiềm ẩn:** Thất thoát tiền mặt, tiêu cực trong khâu kiểm đếm hoặc vi phạm pháp luật về xử lý tiền nghi giả do thiếu sự giám sát và không thực hiện đúng quy trình niêm phong, báo cáo.
- **Mức độ Rủi ro (Risk Level):** `MEDIUM`
- **Trích dẫn văn bản gốc (Source Citation):** `[100/QĐ-NHNO-AT - Quy định nội bộ số 100/QĐ-NHNO-AT | Điều 25 | doc_agr_at01_03]`
- **Yêu cầu Kiểm toán viên:** Phê duyệt bản nháp trước khi đưa vào chương trình kiểm toán chính thức.

#### 3.5. [CHK_CNTT_01] Domain: Bảo mật CNTT & AI (Khối CNTT & Trung tâm Dữ liệu)
- **Câu hỏi kiểm toán:** Hệ thống RAG và các ứng dụng AI tra cứu quy định tại Agribank đã tuân thủ chính sách bảo mật dữ liệu theo cấp độ 3 An toàn thông tin, đồng thời thực hiện mã hóa AES-128/Fernet at-rest cho toàn bộ dữ liệu nhạy cảm lưu trữ hay chưa?
- **Rủi ro tiềm ẩn:** Dữ liệu nhạy cảm lưu trữ trên hệ thống AI/RAG không được mã hóa đúng tiêu chuẩn AES-128/Fernet hoặc không đáp ứng an toàn thông tin cấp độ 3, dẫn đến nguy cơ rò rỉ thông tin bảo mật của ngân hàng.
- **Mức độ Rủi ro (Risk Level):** `HIGH`
- **Trích dẫn văn bản gốc (Source Citation):** `[600/QC-NHNO-CNTT - Quy chế bảo mật CNTT số 600/QC-NHNO-CNTT | Điều 9 | doc_agr_it07_01]`
- **Yêu cầu Kiểm toán viên:** Phê duyệt bản nháp trước khi đưa vào chương trình kiểm toán chính thức.

#### 3.6. [CHK_CNTT_02] Domain: Bảo mật CNTT & AI (Khối CNTT & Trung tâm Dữ liệu)
- **Câu hỏi kiểm toán:** Nhật ký hệ thống (Audit Trail) của ứng dụng RAG Agribank có ghi nhận đầy đủ các trường thông tin (timestamp, user_id, user_role, query, access decision, candidate filtered), lưu dưới định dạng JSON Lines và bảo đảm thời hạn lưu vết tối thiểu 12 tháng không?
- **Rủi ro tiềm ẩn:** Không ghi chép đủ các trường thông tin Audit Log hoặc không lưu trữ đủ 12 tháng dưới định dạng JSON Lines, gây mất khả năng truy vết và phát hiện các hành vi truy cập trái phép vào hệ thống AI.
- **Mức độ Rủi ro (Risk Level):** `HIGH`
- **Trích dẫn văn bản gốc (Source Citation):** `[600/QC-NHNO-CNTT - Quy chế bảo mật CNTT số 600/QC-NHNO-CNTT | Điều 16 | doc_agr_it07_02]`
- **Yêu cầu Kiểm toán viên:** Phê duyệt bản nháp trước khi đưa vào chương trình kiểm toán chính thức.

#### 3.7. [CHK_CNTT_03] Domain: Bảo mật CNTT & AI (Khối CNTT & Trung tâm Dữ liệu)
- **Câu hỏi kiểm toán:** Hệ thống công nghệ thông tin được quy hoạch và triển khai có bảo đảm an toàn, bảo mật thông tin, đáp ứng khả năng hỗ trợ hoạt động nghiệp vụ, quản trị và các yêu cầu báo cáo, thống kê theo quy định hay không?
- **Rủi ro tiềm ẩn:** Thiết kế hoặc triển khai hệ thống CNTT không đảm bảo tính an toàn, bảo mật thông tin hoặc không đáp ứng đầy đủ yêu cầu quản trị và báo cáo nghiệp vụ.
- **Mức độ Rủi ro (Risk Level):** `MEDIUM`
- **Trích dẫn văn bản gốc (Source Citation):** `[01/2025/TT-NHNN - Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 8. Hồ sơ đề nghị cấp Giấy phép lần đầu | doc_177271_điều_8__hồ_sơ_đề_nghị_cấp_giấy_phép_lần_đầu_8]`
- **Yêu cầu Kiểm toán viên:** Phê duyệt bản nháp trước khi đưa vào chương trình kiểm toán chính thức.

#### 3.8. [CHK_CNTT_04] Domain: Bảo mật CNTT & AI (Khối CNTT & Trung tâm Dữ liệu)
- **Câu hỏi kiểm toán:** Cơ sở dữ liệu lưu trữ trên các hệ thống công nghệ thông tin có được duy trì hoạt động liên tục, ổn định, thông suốt, thể hiện lịch sử các lần cập nhật/chỉnh sửa thông tin và được lưu trữ, bảo mật, bảo đảm an toàn thông tin theo đúng quy định không?
- **Rủi ro tiềm ẩn:** Hệ thống cơ sở dữ liệu bị gián đoạn, thiếu cơ chế lưu lịch sử cập nhật/chỉnh sửa hoặc không đảm bảo an toàn thông tin, dẫn đến nguy cơ mất tính toàn vẹn và sẵn sàng của dữ liệu.
- **Mức độ Rủi ro (Risk Level):** `MEDIUM`
- **Trích dẫn văn bản gốc (Source Citation):** `[46/2023/NĐ-CP - Nghị định số 46/2023/NĐ-CP Quy định chi tiết thi hành một số điều của Luật Kinh doanh bảo hiểm | Điều 6. Nguyên tắc xây dựng, quản lý, khai thác và sử dụng Cơ sở dữ liệu về hoạt động kinh doanh bảo hiểm | doc_163441_điều_6__nguyên_tắc_xây_dựng__quản_lý__khai_thác_và_sử_dụng_cơ_sở_dữ_liệu_về_hoạt_động_kinh_doanh_bảo_hiểm_6]`
- **Yêu cầu Kiểm toán viên:** Phê duyệt bản nháp trước khi đưa vào chương trình kiểm toán chính thức.

---
CHECKLIST GENERATOR ENGINE: PASS
CHECKLIST ITEMS CREATED: 8
CITATIONS ATTACHED: YES