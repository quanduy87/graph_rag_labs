---
id: RR-002
type: RuiRo
verification_status: VERIFIED
data_origin: SYNTHETIC
---

# RR-002 - Phê duyệt tín dụng vượt thẩm quyền

## Thông tin cơ bản
- **Mã rủi ro**: RR-002
- **Danh mục**: Rui ro tin dung
- **Mức độ rủi ro tiềm ẩn (Inherent)**: Cao
- **Mức độ rủi ro còn lại (Residual)**: Trung binh
- **Mã đơn vị sở hữu**: `DV-CREDIT`

## Diễn giải Diễn biến Rủi ro
- **Mô tả**: Kiểm tra hạn mức phê duyệt không hiệu lực
- **Nguyên nhân (Cause)**: Phân quyền trên hệ thống không cập nhật
- **Sự kiện (Event)**: Khoản vay được phê duyệt vượt thẩm quyền
- **Hậu quả (Impact)**: Tăng nợ xấu và vi phạm quy định

## Kiểm soát giảm thiểu (Controls)
- [[KS-002 - Kiểm tra hạn mức phê duyệt trên hệ thống]]
  - **Relationship**: `MITIGATES`
  - **Bằng chứng**: *Dữ liệu mô phỏng: kiểm tra hạn mức ngăn phê duyệt vượt thẩm quyền*
  - **Trạng thái**: `VERIFIED`

## Sự kiện rủi ro ghi nhận (Observed Events)
- [[SK-002 - Sự kiện SK-002 - Risk RR-002]]
  - **Relationship**: `OBSERVED_AS`
  - **Bằng chứng**: *Dữ liệu mô phỏng: sự kiện vượt thẩm quyền*
  - **Trạng thái**: `VERIFIED`
