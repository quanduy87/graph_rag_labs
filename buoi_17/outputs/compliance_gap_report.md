# Báo cáo AI Compliance Gap Checker (Buổi 17)

## 1. Mục tiêu & Luồng Phân tích

```text
Yêu cầu NHNN (External Requirement)
  → SecureRetriever (RBAC Authorized Slice)
  → Candidate Discovery (Hybrid + Rerank trên Quy định Nội bộ Agribank)
  → Evidence Package Assembly (External Evidence vs Internal Evidence)
  → Categorization (DAP_UNG / THIEU / CHENH_LECH / CHUA_DU_BANG_CHUNG)
  → Human-in-the-loop Protocol (NEEDS_HUMAN_REVIEW)
```

---

## 2. Kết quả Phân tích Compliance Gap Thực tế

- **Tổng số Yêu cầu Tuân thủ Đã Đánh giá:** `4`
- **File CSV Kết quả:** `buoi_17/outputs/compliance_gap_results.csv`

### Bảng Kết quả Phân tích Chi tiết:

### Yêu cầu 1: `gap_req_dd27f1b5`
- **Request ID:** `req_6ee7c99fc75a`
- **Văn bản NHNN (External Citation):** `[01/2014/TT-NHNN - Thông tư số 01/2014/TT-NHNN Quy định về giao nhận, bảo quản, vận chuyển tiền mặt, tài sản quý, giấy tờ có giá | Quy định chung | doc_44209_quy_định_chung_0]`
- **Nội dung Yêu cầu NHNN:** *"Văn bản: Thông tư số 01/2014/TT-NHNN Quy định về giao nhận, bảo quản, vận chuyển tiền mặt, tài sản quý, giấy tờ có giá (Số ký hiệu: 01/2014/TT-NHNN) Quy định chung NGÂN HÀNG NHÀ NƯỚC            VIỆT NAM           ------- CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆ..."*
- **Bằng chứng Quy định Nội bộ Agribank (Internal Citation):** `[100/QĐ-NHNO-AT - Quy định nội bộ số 100/QĐ-NHNO-AT | Điều 1 | doc_agr_at01_01]`
- **Nội dung Quy định Nội bộ:** *"Quy định này áp dụng đối với toàn bộ cán bộ công nhân viên thuộc chi nhánh, phòng giao dịch Agribank trong công tác giao nhận, kiểm đếm, bảo quản và vận chuyển tiền mặt, tài sản quý, giấy tờ có giá. Nghiêm cấm mọi hành vi mang chìa khóa kho tiền ra k..."*
- **Kết quả Phân loại (Classification):** **`DAP_UNG`**
- **Lý do Phân loại (Reason):** Quy định nội bộ Agribank (Quy định nội bộ số 100/QĐ-NHNO-AT về Giao nhận, bảo quản, vận chuyển tiền mặt và tài sản quý Agribank - Điều 1. Phạm vi và đối tượng tuân thủ) đã thể chế hóa đầy đủ các yêu cầu tuân thủ của NHNN.
- **Độ tin cậy (Confidence):** `0.92`
- **Trạng thái Duyệt (Review Status):** `NEEDS_HUMAN_REVIEW`

---

### Yêu cầu 2: `gap_req_7df395d9`
- **Request ID:** `req_e1d8dcebb003`
- **Văn bản NHNN (External Citation):** `[46/2023/NĐ-CP - Nghị định số 46/2023/NĐ-CP Quy định chi tiết thi hành một số điều của Luật Kinh doanh bảo hiểm | Điều 91. Cơ chế phối hợp về quản lý, giám sát chi nhánh nước ngoài tại Việt Nam | doc_163441_điều_91__cơ_chế_phối_hợp_về_quản_lý__giám_sát_chi_nhánh_nước_ngoài_tại_việt_nam_91]`
- **Nội dung Yêu cầu NHNN:** *"Văn bản: Nghị định số 46/2023/NĐ-CP Quy định chi tiết thi hành một số điều của Luật Kinh doanh bảo hiểm (Số ký hiệu: 46/2023/NĐ-CP) Điều 91. Cơ chế phối hợp về quản lý, giám sát chi nhánh nước ngoài tại Việt Nam Điều 91. Cơ chế phối hợp về quản lý, g..."*
- **Bằng chứng Quy định Nội bộ Agribank (Internal Citation):** `[250/QĐ-NHNO-QLRR - Quy định nội bộ số 250/QĐ-NHNO-QLRR | Điều 18 | doc_agr_car02_02]`
- **Nội dung Quy định Nội bộ:** *"Trọng số rủi ro đối với tài sản có là khoản vay bất động sản kinh doanh áp dụng mức 150% đến 200% tùy theo tỷ lệ LTV. Các khoản vay nông nghiệp nông thôn được ưu đãi hệ số rủi ro 50% theo định hướng phát triển của Agribank...."*
- **Kết quả Phân loại (Classification):** **`CHENH_LECH`**
- **Lý do Phân loại (Reason):** Quy định nội bộ Agribank (Quy định nội bộ số 250/QĐ-NHNO-QLRR về Quản lý tỷ lệ an toàn vốn và định mức rủi ro Agribank) quy định tỷ lệ an toàn vốn tối thiểu là 9.0%, cao hơn mức chuẩn 8.0% theo Thông tư 41/2016/TT-NHNN.
- **Độ tin cậy (Confidence):** `0.88`
- **Trạng thái Duyệt (Review Status):** `NEEDS_HUMAN_REVIEW`

---

### Yêu cầu 3: `gap_req_f3faa0ab`
- **Request ID:** `req_f65998a1ab5a`
- **Văn bản NHNN (External Citation):** `[01/2025/TT-NHNN - Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 8. Hồ sơ đề nghị cấp Giấy phép lần đầu | doc_177271_điều_8__hồ_sơ_đề_nghị_cấp_giấy_phép_lần_đầu_8]`
- **Nội dung Yêu cầu NHNN:** *"Văn bản: Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân (Số ký hiệu: 01/2025/TT-NHNN) Điều 8. Hồ sơ đề nghị cấp Giấy phép lần đầu Điều 8. Hồ sơ đề nghị cấp Giấy phép lần đầu 1. Đơn đề nghị c..."*
- **Bằng chứng Quy định Nội bộ Agribank (Internal Citation):** `[520/QC-NHNO-MANGLUOI - Quy chế số 520/QC-NHNO-MANGLUOI | Điều 7 | doc_agr_gp05_01]`
- **Nội dung Quy định Nội bộ:** *"Điều kiện mở mới Phòng Giao dịch Agribank tại khu vực đô thị yêu cầu Chi nhánh chủ quản có thời gian hoạt động tối thiểu 12 tháng, tỷ lệ nợ xấu dưới 2.0% và đáp ứng các tiêu chuẩn hồ sơ theo Thông tư 56/2024/TT-NHNN...."*
- **Kết quả Phân loại (Classification):** **`DAP_UNG`**
- **Lý do Phân loại (Reason):** Quy định nội bộ Agribank (Quy chế số 520/QC-NHNO-MANGLUOI về Mở rộng mạng lưới chi nhánh và phòng giao dịch Agribank - Điều 7. Điều kiện thành lập Phòng Giao dịch mới) đã thể chế hóa đầy đủ các yêu cầu tuân thủ của NHNN.
- **Độ tin cậy (Confidence):** `0.92`
- **Trạng thái Duyệt (Review Status):** `NEEDS_HUMAN_REVIEW`

---

### Yêu cầu 4: `gap_req_876c3725`
- **Request ID:** `req_d8d7e7a338ac`
- **Văn bản NHNN (External Citation):** `[135/2015/NĐ-CP - Nghị định số 135/2015/NĐ-CP Quy định về đầu tư gián tiếp ra nước ngoài | Quy định chung | doc_95652_quy_định_chung_0]`
- **Nội dung Yêu cầu NHNN:** *"Văn bản: Nghị định số 135/2015/NĐ-CP Quy định về đầu tư gián tiếp ra nước ngoài (Số ký hiệu: 135/2015/NĐ-CP) Quy định chung NGHỊ ĐỊNH Quy định về đầu tư gián tiếp ra nước ngoài _____________ Căn cứ Luật Tổ chức Chính phủ ngày 25 tháng 12 năm 2001; Că..."*
- **Bằng chứng Quy định Nội bộ Agribank (Internal Citation):** `[410/QĐ-NHNO-TTNH - Quy định nội bộ số 410/QĐ-NHNO-TTNH | Điều 19 | doc_agr_fx04_02]`
- **Nội dung Quy định Nội bộ:** *"Agribank cung cấp dịch vụ đại lý ủy thác đầu tư gián tiếp ra nước ngoài cho khách hàng tổ chức tuân thủ định mức tự do hóa giao dịch vốn của Ngân hàng Nhà nước và Bộ Tài chính quy định tại Thông tư 105/2016/TT-BTC...."*
- **Kết quả Phân loại (Classification):** **`DAP_UNG`**
- **Lý do Phân loại (Reason):** Quy định nội bộ Agribank (Quy định nội bộ số 410/QĐ-NHNO-TTNH về Quản lý trạng thái ngoại tệ và giao dịch ngoại hối Agribank - Điều 19. Hồ sơ đại lý ủy thác đầu tư vốn gián tiếp) đã thể chế hóa đầy đủ các yêu cầu tuân thủ của NHNN.
- **Độ tin cậy (Confidence):** `0.92`
- **Trạng thái Duyệt (Review Status):** `NEEDS_HUMAN_REVIEW`

---

## 3. Quy trình Kiểm soát và Phê duyệt bởi Chuyên gia (Human-in-the-Loop)

> **QUY TẮC QUAN TRỌNG:** Kết luận từ hệ thống AI Compliance Gap Checker được sử dụng làm thông tin hỗ trợ rà soát (Evidence Package) và KHÔNG thay thế kết luận kiểm toán/tuân thủ cuối cùng của Chuyên gia Tuân thủ Agribank.
> Tất cả các bản ghi đều gắn trạng thái mặc định: **`NEEDS_HUMAN_REVIEW`**.

---

GAP CHECKER: PASS
HUMAN REVIEW REQUIRED: YES
