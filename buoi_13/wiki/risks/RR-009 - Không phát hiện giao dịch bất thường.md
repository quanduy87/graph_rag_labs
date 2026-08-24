---
id: RR-009
type: RuiRo
verification_status: VERIFIED
data_origin: SYNTHETIC
---

# RR-009 - Không phát hiện giao dịch bất thường

## Thông tin cơ bản
- **Mã rủi ro**: RR-009
- **Danh mục**: Rui ro gian lan
- **Mức độ rủi ro tiềm ẩn (Inherent)**: Cao
- **Mức độ rủi ro còn lại (Residual)**: Trung binh
- **Mã đơn vị sở hữu**: `DV-OPS`

## Diễn giải Diễn biến Rủi ro
- **Mô tả**: Luật phát hiện gian lận không được cập nhật
- **Nguyên nhân (Cause)**: Ngưỡng cảnh báo không phù hợp
- **Sự kiện (Event)**: Giao dịch nghi ngờ không bị chặn kịp thời
- **Hậu quả (Impact)**: Tổn thất tài chính và uy tín

## Kiểm soát giảm thiểu (Controls)
- [[KS-009 - Hiệu chỉnh luật phát hiện giao dịch gian lận]]
  - **Relationship**: `MITIGATES`
  - **Bằng chứng**: *Dữ liệu mô phỏng: hiệu chỉnh luật giảm bỏ sót giao dịch bất thường*
  - **Trạng thái**: `VERIFIED`

## Sự kiện rủi ro ghi nhận (Observed Events)
- [[SK-009 - Sự kiện SK-009 - Risk RR-009]]
  - **Relationship**: `OBSERVED_AS`
  - **Bằng chứng**: *Dữ liệu mô phỏng: sự kiện không phát hiện bất thường*
  - **Trạng thái**: `VERIFIED`
