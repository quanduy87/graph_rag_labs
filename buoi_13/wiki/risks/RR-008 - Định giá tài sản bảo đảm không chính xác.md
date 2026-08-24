---
id: RR-008
type: RuiRo
verification_status: VERIFIED
data_origin: SYNTHETIC
---

# RR-008 - Định giá tài sản bảo đảm không chính xác

## Thông tin cơ bản
- **Mã rủi ro**: RR-008
- **Danh mục**: Rui ro tin dung
- **Mức độ rủi ro tiềm ẩn (Inherent)**: Cao
- **Mức độ rủi ro còn lại (Residual)**: Trung binh
- **Mã đơn vị sở hữu**: `DV-CREDIT`

## Diễn giải Diễn biến Rủi ro
- **Mô tả**: Dữ liệu định giá không độc lập hoặc hết hạn
- **Nguyên nhân (Cause)**: Thiếu rà soát lại giá trị tài sản
- **Sự kiện (Event)**: Tài sản bảo đảm được định giá cao hơn thực tế
- **Hậu quả (Impact)**: Tăng tổn thất khi xử lý nợ

## Kiểm soát giảm thiểu (Controls)
- [[KS-008 - Rà soát độc lập định giá tài sản bảo đảm]]
  - **Relationship**: `MITIGATES`
  - **Bằng chứng**: *Dữ liệu mô phỏng: rà soát độc lập giảm sai định giá*
  - **Trạng thái**: `VERIFIED`

## Sự kiện rủi ro ghi nhận (Observed Events)
- [[SK-008 - Sự kiện SK-008 - Risk RR-008]]
  - **Relationship**: `OBSERVED_AS`
  - **Bằng chứng**: *Dữ liệu mô phỏng: sự kiện sai định giá tài sản*
  - **Trạng thái**: `VERIFIED`
