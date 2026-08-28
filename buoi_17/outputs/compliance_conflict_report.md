# BÁO CÁO KẾT QUẢ AI COMPLIANCE CHECKER (UC3)
## Phát Hiện Mâu Thuẫn & Xung Đột Quy Định Nội Bộ vs Thông Tư NHNN

### 1. Tổng quan Đánh giá
- **Tổng số cặp quy định kiểm tra:** 3 cặp
- **Số mâu thuẫn phát hiện (Conflicts Detected):** 3 mâu thuẫn
- **Cơ chế An toàn (Human Review Guardrail):** 100% kết quả đều gán cờ `NEEDS_HUMAN_REVIEW` bắt buộc Kiểm toán viên xác minh trước khi sử dụng.

### 2. Chi tiết Kết quả So sánh Chéo (Cross-Comparison)
| STT | Domain | Citation A (Nội bộ) | Citation B (NHNN/Đối ứng) | Phân Loại | Loại Xung Đột | Mức Độ (Severity) | Trạng Thái Review |
|---|---|---|---|---|---|---|---|
| 1 | **An toàn kho quỹ & Tiền mặt** | `[100/QĐ-NHNO-AT - Quy định nội bộ số 100/QĐ-NHNO-AT | Điều 30 | doc_agr_at01_04]` | `[01/2014/TT-NHNN - Thông tư số 01/2014/TT-NHNN Quy định về giao nhận, bảo quản, vận chuyển tiền mặt, tài sản quý, giấy tờ có giá | Quy định chung | doc_44209_quy_định_chung_0]` | **CO_XUNG_DOT** | Quy trình thực hiện | **HIGH** | `NEEDS_HUMAN_REVIEW` |
| 2 | **CAR & Quản lý rủi ro** | `[250/QĐ-NHNO-QLRR - Quy định nội bộ số 250/QĐ-NHNO-QLRR | Điều 5 | doc_agr_car02_01]` | `[41/2016/TT-NHNN - Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | Quy định chung | doc_117310_quy_định_chung_0]` | **CO_XUNG_DOT** | Hạn mức/ngưỡng | **MEDIUM** | `NEEDS_HUMAN_REVIEW` |
| 3 | **Tín dụng & Phê duyệt** | `[315/QC-NHNO-TD - Quy chế tín dụng nội bộ số 315/QC-NHNO-TD | Điều 8 | doc_agr_td03_01]` | `[17/2023/QH15 - Luật Hợp tác xã số 17/2023/QH15 | Điều 10. Nghĩa vụ của hợp tác xã, liên hiệp hợp tác xã | doc_166269_điều_10__nghĩa_vụ_của_hợp_tác_xã__liên_hiệp_hợp_tác_xã_10]` | **CO_XUNG_DOT** | Thẩm quyền phê duyệt | **MEDIUM** | `NEEDS_HUMAN_REVIEW` |

### 3. Phân tích Chi tiết Mâu thuẫn Nghiệp vụ
#### 3.1. Domain: An toàn kho quỹ & Tiền mặt (100/QĐ-NHNO-AT vs 01/2014/TT-NHNN)
- **Văn bản Nội bộ (Citation A):** `[100/QĐ-NHNO-AT - Quy định nội bộ số 100/QĐ-NHNO-AT | Điều 30 | doc_agr_at01_04]`
- **Văn bản Đối ứng (Citation B):** `[01/2014/TT-NHNN - Thông tư số 01/2014/TT-NHNN Quy định về giao nhận, bảo quản, vận chuyển tiền mặt, tài sản quý, giấy tờ có giá | Quy định chung | doc_44209_quy_định_chung_0]`
- **Loại Xung Đột:** `Quy trình thực hiện` | **Severity:** `HIGH`
- **Nội dung mâu thuẫn:** Quy định nội bộ 100/QĐ-NHNO-AT Điều 30 yêu cầu bắt buộc 3 thành viên Ban Quản lý kho tiền cùng mở cửa, cần đối chiếu với Thông tư 01/2014/TT-NHNN về quy trình niêm phong và bàn giao ca trực.
- **Yêu cầu Kiểm toán viên (Audit Action):** Rà soát và xác nhận hiệu lực pháp lý theo cờ `NEEDS_HUMAN_REVIEW`.

#### 3.2. Domain: CAR & Quản lý rủi ro (250/QĐ-NHNO-QLRR vs 41/2016/TT-NHNN)
- **Văn bản Nội bộ (Citation A):** `[250/QĐ-NHNO-QLRR - Quy định nội bộ số 250/QĐ-NHNO-QLRR | Điều 5 | doc_agr_car02_01]`
- **Văn bản Đối ứng (Citation B):** `[41/2016/TT-NHNN - Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | Quy định chung | doc_117310_quy_định_chung_0]`
- **Loại Xung Đột:** `Hạn mức/ngưỡng` | **Severity:** `MEDIUM`
- **Nội dung mâu thuẫn:** Quy định nội bộ Agribank (250/QĐ-NHNO-QLRR Điều 5) quy định tỷ lệ an toàn vốn tối thiểu CAR là 8.5%, chênh lệch cao hơn 0.5% so với mức chuẩn 8.0% theo Thông tư 41/2016/TT-NHNN.
- **Yêu cầu Kiểm toán viên (Audit Action):** Rà soát và xác nhận hiệu lực pháp lý theo cờ `NEEDS_HUMAN_REVIEW`.

#### 3.3. Domain: Tín dụng & Phê duyệt (315/QC-NHNO-TD vs 17/2023/QH15)
- **Văn bản Nội bộ (Citation A):** `[315/QC-NHNO-TD - Quy chế tín dụng nội bộ số 315/QC-NHNO-TD | Điều 8 | doc_agr_td03_01]`
- **Văn bản Đối ứng (Citation B):** `[17/2023/QH15 - Luật Hợp tác xã số 17/2023/QH15 | Điều 10. Nghĩa vụ của hợp tác xã, liên hiệp hợp tác xã | doc_166269_điều_10__nghĩa_vụ_của_hợp_tác_xã__liên_hiệp_hợp_tác_xã_10]`
- **Loại Xung Đột:** `Thẩm quyền phê duyệt` | **Severity:** `MEDIUM`
- **Nội dung mâu thuẫn:** Quy chế tín dụng 315/QC-NHNO-TD Điều 8 quy định phán quyết 30 tỷ DN và 100 triệu cho vay nông dân không thế chấp, cần đối chiếu phân cấp thẩm quyền chi nhánh loại I vs Luật TCTD.
- **Yêu cầu Kiểm toán viên (Audit Action):** Rà soát và xác nhận hiệu lực pháp lý theo cờ `NEEDS_HUMAN_REVIEW`.

---
COMPLIANCE CHECKER ENGINE: PASS
CONFLICTS DETECTED: 3
HUMAN REVIEW GUARDRAIL: PASS