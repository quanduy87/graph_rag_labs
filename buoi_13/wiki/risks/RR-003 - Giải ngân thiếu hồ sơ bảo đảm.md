---
id: RR-003
type: RuiRo
verification_status: VERIFIED
data_origin: SYNTHETIC
---

# RR-003 - Giải ngân thiếu hồ sơ bảo đảm

## Thông tin cơ bản
- **Mã rủi ro**: RR-003
- **Danh mục**: Rui ro tin dung
- **Mức độ rủi ro tiềm ẩn (Inherent)**: Cao
- **Mức độ rủi ro còn lại (Residual)**: Trung binh
- **Mã đơn vị sở hữu**: `DV-CREDIT`

## Diễn giải Diễn biến Rủi ro
- **Mô tả**: Hồ sơ giải ngân chưa đủ điều kiện
- **Nguyên nhân (Cause)**: Kiểm tra điều kiện tiên quyết bị bỏ qua
- **Sự kiện (Event)**: Giải ngân khi thiếu chứng từ bắt buộc
- **Hậu quả (Impact)**: Khó thu hồi nợ và vi phạm quy trình

## Kiểm soát giảm thiểu (Controls)
- [[KS-003 - Checklist điều kiện giải ngân bắt buộc]]
  - **Relationship**: `MITIGATES`
  - **Bằng chứng**: *Dữ liệu mô phỏng: checklist ngăn giải ngân thiếu hồ sơ*
  - **Trạng thái**: `VERIFIED`

## Sự kiện rủi ro ghi nhận (Observed Events)
- [[SK-003 - Sự kiện SK-003 - Risk RR-003]]
  - **Relationship**: `OBSERVED_AS`
  - **Bằng chứng**: *Dữ liệu mô phỏng: sự kiện giải ngân thiếu hồ sơ*
  - **Trạng thái**: `VERIFIED`
