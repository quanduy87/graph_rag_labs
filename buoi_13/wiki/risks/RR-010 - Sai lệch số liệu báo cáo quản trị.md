---
id: RR-010
type: RuiRo
verification_status: VERIFIED
data_origin: SYNTHETIC
---

# RR-010 - Sai lệch số liệu báo cáo quản trị

## Thông tin cơ bản
- **Mã rủi ro**: RR-010
- **Danh mục**: Rui ro bao cao
- **Mức độ rủi ro tiềm ẩn (Inherent)**: Trung binh
- **Mức độ rủi ro còn lại (Residual)**: Thap
- **Mã đơn vị sở hữu**: `DV-FINANCE`

## Diễn giải Diễn biến Rủi ro
- **Mô tả**: Dữ liệu nguồn không được đối chiếu
- **Nguyên nhân (Cause)**: Thay đổi dữ liệu không có kiểm soát
- **Sự kiện (Event)**: Báo cáo quản trị có số liệu sai
- **Hậu quả (Impact)**: Quyết định quản trị sai lệch

## Kiểm soát giảm thiểu (Controls)
- [[KS-010 - Đối chiếu dữ liệu nguồn trước khi phát hành báo cáo]]
  - **Relationship**: `MITIGATES`
  - **Bằng chứng**: *Dữ liệu mô phỏng: đối chiếu nguồn giảm sai lệch báo cáo*
  - **Trạng thái**: `VERIFIED`

## Sự kiện rủi ro ghi nhận (Observed Events)
- [[SK-010 - Sự kiện SK-010 - Risk RR-010]]
  - **Relationship**: `OBSERVED_AS`
  - **Bằng chứng**: *Dữ liệu mô phỏng: sự kiện sai lệch báo cáo*
  - **Trạng thái**: `VERIFIED`
