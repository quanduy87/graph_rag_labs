---
id: RR-006
type: RuiRo
verification_status: VERIFIED
data_origin: SYNTHETIC
---

# RR-006 - Gian lận giả mạo yêu cầu chuyển tiền

## Thông tin cơ bản
- **Mã rủi ro**: RR-006
- **Danh mục**: Rui ro gian lan
- **Mức độ rủi ro tiềm ẩn (Inherent)**: Cao
- **Mức độ rủi ro còn lại (Residual)**: Trung binh
- **Mã đơn vị sở hữu**: `DV-OPS`

## Diễn giải Diễn biến Rủi ro
- **Mô tả**: Nhận diện và xác thực yêu cầu chưa đủ mạnh
- **Nguyên nhân (Cause)**: Nhân viên không xác minh kênh liên lạc
- **Sự kiện (Event)**: Yêu cầu chuyển tiền giả mạo được xử lý
- **Hậu quả (Impact)**: Tổn thất tài chính

## Kiểm soát giảm thiểu (Controls)
- [[KS-006 - Xác thực hai kênh với lệnh chuyển tiền ngoại lệ]]
  - **Relationship**: `MITIGATES`
  - **Bằng chứng**: *Dữ liệu mô phỏng: xác thực hai kênh giảm gian lận chuyển tiền*
  - **Trạng thái**: `VERIFIED`

## Sự kiện rủi ro ghi nhận (Observed Events)
- [[SK-006 - Sự kiện SK-006 - Risk RR-006]]
  - **Relationship**: `OBSERVED_AS`
  - **Bằng chứng**: *Dữ liệu mô phỏng: sự kiện giả mạo chuyển tiền*
  - **Trạng thái**: `VERIFIED`
