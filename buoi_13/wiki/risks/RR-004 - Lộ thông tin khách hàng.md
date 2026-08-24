---
id: RR-004
type: RuiRo
verification_status: VERIFIED
data_origin: SYNTHETIC
---

# RR-004 - Lộ thông tin khách hàng

## Thông tin cơ bản
- **Mã rủi ro**: RR-004
- **Danh mục**: Rui ro cong nghe thong tin
- **Mức độ rủi ro tiềm ẩn (Inherent)**: Cao
- **Mức độ rủi ro còn lại (Residual)**: Trung binh
- **Mã đơn vị sở hữu**: `DV-IT`

## Diễn giải Diễn biến Rủi ro
- **Mô tả**: Quyền truy cập dữ liệu không được kiểm soát phù hợp
- **Nguyên nhân (Cause)**: Cấp quyền vượt nhu cầu công việc
- **Sự kiện (Event)**: Dữ liệu khách hàng bị truy cập hoặc chia sẻ trái phép
- **Hậu quả (Impact)**: Vi phạm bảo mật và tổn hại uy tín

## Kiểm soát giảm thiểu (Controls)
- [[KS-004 - Rà soát quyền truy cập định kỳ]]
  - **Relationship**: `MITIGATES`
  - **Bằng chứng**: *Dữ liệu mô phỏng: rà soát quyền hạn giảm lộ dữ liệu*
  - **Trạng thái**: `VERIFIED`

## Sự kiện rủi ro ghi nhận (Observed Events)
- [[SK-004 - Sự kiện SK-004 - Risk RR-004]]
  - **Relationship**: `OBSERVED_AS`
  - **Bằng chứng**: *Dữ liệu mô phỏng: sự kiện quyền truy cập quá mức*
  - **Trạng thái**: `VERIFIED`
