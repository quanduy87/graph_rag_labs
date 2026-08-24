---
id: RR-001
type: RuiRo
verification_status: VERIFIED
data_origin: SYNTHETIC
---

# RR-001 - Giao dịch chuyển tiền bị hạch toán sai

## Thông tin cơ bản
- **Mã rủi ro**: RR-001
- **Danh mục**: Rui ro van hanh
- **Mức độ rủi ro tiềm ẩn (Inherent)**: Cao
- **Mức độ rủi ro còn lại (Residual)**: Trung binh
- **Mã đơn vị sở hữu**: `DV-OPS`

## Diễn giải Diễn biến Rủi ro
- **Mô tả**: Đối soát giao dịch cuối ngày không đầy đủ
- **Nguyên nhân (Cause)**: Thiếu đối chiếu giữa hệ thống thanh toán và sổ cái
- **Sự kiện (Event)**: Giao dịch được ghi nhận sai trạng thái
- **Hậu quả (Impact)**: Tổn thất tài chính và khiếu nại khách hàng

## Kiểm soát giảm thiểu (Controls)
- [[KS-001 - Đối soát tự động giao dịch và sổ cái]]
  - **Relationship**: `MITIGATES`
  - **Bằng chứng**: *Dữ liệu mô phỏng: đối soát tự động giảm nguy cơ hạch toán sai*
  - **Trạng thái**: `VERIFIED`

## Sự kiện rủi ro ghi nhận (Observed Events)
- [[SK-001 - Sự kiện SK-001 - Risk RR-001]]
  - **Relationship**: `OBSERVED_AS`
  - **Bằng chứng**: *Dữ liệu mô phỏng: sự kiện đối soát giao dịch*
  - **Trạng thái**: `VERIFIED`
