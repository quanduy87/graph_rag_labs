---
id: RR-007
type: RuiRo
verification_status: VERIFIED
data_origin: SYNTHETIC
---

# RR-007 - Chậm báo cáo giao dịch đáng ngờ

## Thông tin cơ bản
- **Mã rủi ro**: RR-007
- **Danh mục**: Rui ro tuan thu
- **Mức độ rủi ro tiềm ẩn (Inherent)**: Cao
- **Mức độ rủi ro còn lại (Residual)**: Trung binh
- **Mã đơn vị sở hữu**: `DV-COMPLIANCE`

## Diễn giải Diễn biến Rủi ro
- **Mô tả**: Theo dõi cảnh báo AML không kịp thời
- **Nguyên nhân (Cause)**: Khối lượng cảnh báo vượt năng lực xử lý
- **Sự kiện (Event)**: Báo cáo giao dịch đáng ngờ nộp muộn
- **Hậu quả (Impact)**: Chế tài và rủi ro pháp lý

## Kiểm soát giảm thiểu (Controls)
- [[KS-007 - Theo dõi SLA xử lý cảnh báo AML]]
  - **Relationship**: `MITIGATES`
  - **Bằng chứng**: *Dữ liệu mô phỏng: theo dõi SLA giảm nguy cơ báo cáo muộn*
  - **Trạng thái**: `VERIFIED`

## Sự kiện rủi ro ghi nhận (Observed Events)
- [[SK-007 - Sự kiện SK-007 - Risk RR-007]]
  - **Relationship**: `OBSERVED_AS`
  - **Bằng chứng**: *Dữ liệu mô phỏng: sự kiện báo cáo AML muộn*
  - **Trạng thái**: `VERIFIED`
