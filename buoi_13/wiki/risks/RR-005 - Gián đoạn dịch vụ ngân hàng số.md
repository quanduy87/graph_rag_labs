---
id: RR-005
type: RuiRo
verification_status: VERIFIED
data_origin: SYNTHETIC
---

# RR-005 - Gián đoạn dịch vụ ngân hàng số

## Thông tin cơ bản
- **Mã rủi ro**: RR-005
- **Danh mục**: Rui ro cong nghe thong tin
- **Mức độ rủi ro tiềm ẩn (Inherent)**: Cao
- **Mức độ rủi ro còn lại (Residual)**: Trung binh
- **Mã đơn vị sở hữu**: `DV-IT`

## Diễn giải Diễn biến Rủi ro
- **Mô tả**: Hệ thống thanh toán trực tuyến không sẵn sàng
- **Nguyên nhân (Cause)**: Kế hoạch năng lực và dự phòng chưa đầy đủ
- **Sự kiện (Event)**: Dịch vụ ngân hàng số bị gián đoạn
- **Hậu quả (Impact)**: Mất doanh thu và khiếu nại khách hàng

## Kiểm soát giảm thiểu (Controls)
- [[KS-005 - Kiểm thử khả năng chịu tải và chuyển đổi dự phòng]]
  - **Relationship**: `MITIGATES`
  - **Bằng chứng**: *Dữ liệu mô phỏng: kiểm thử dự phòng giảm gián đoạn dịch vụ*
  - **Trạng thái**: `VERIFIED`

## Sự kiện rủi ro ghi nhận (Observed Events)
- [[SK-005 - Sự kiện SK-005 - Risk RR-005]]
  - **Relationship**: `OBSERVED_AS`
  - **Bằng chứng**: *Dữ liệu mô phỏng: sự kiện gián đoạn dịch vụ*
  - **Trạng thái**: `VERIFIED`
