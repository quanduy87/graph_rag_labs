# Báo cáo Phân loại Dữ liệu Đầu vào Compliance Gap Checker (Buổi 17)

## 1. Tổng quan Tập Dữ liệu

- **Nguồn dữ liệu đánh giá:** `buoi_17/data/chunks_combined_secure.csv (Kết hợp dữ liệu Buổi 16 và Quy định Nội bộ Agribank)`
- **Tổng số Chunks:** `811`
- **Tổng số Văn bản (Unique Documents):** `25`
- **Số lượng Văn bản Quy định Bên ngoài (EXTERNAL_REQUIREMENT):** `15`
- **Số lượng Văn bản Quy định Nội bộ Agribank (INTERNAL_POLICY):** `10`

---

## 2. Nguyên tắc Phân loại Dựa trên Bằng chứng Thực tế (Evidence-Based Classification)

1. **EXTERNAL_REQUIREMENT:** Các văn bản quy phạm pháp luật do Cơ quan Nhà nước (Ngân hàng Nhà nước Việt Nam, Chính phủ, Quốc hội, Bộ Tài chính) ban hành (vd: Thông tư, Nghị định, Luật).
2. **INTERNAL_POLICY:** Các văn bản quy định, quy chế nội bộ do Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) ban hành (vd: Quyết định `QĐ-NHNO`, Quy chế `QC-NHNO`).

---

## 3. Danh mục Chi tiết Các Văn bản (Document Catalog)

| Stt | Document ID | Tên Văn bản | Loại VB | Cơ quan Ban hành | Phân loại | Evidence Phân loại |
| :---: | :--- | :--- | :---: | :--- | :---: | :--- |
| 1 | `44209` | Thông tư số 01/2014/TT-NHNN Quy định về giao nhận, bảo quản, vận chuyển tiền mặt, tài sản quý, giấy tờ có giá | Thông tư | Ngân hàng Nhà nước Việt Nam | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Ngân hàng Nhà nước Việt Nam' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 2 | `177271` | Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Thông tư | Ngân hàng Nhà nước Việt Nam | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Ngân hàng Nhà nước Việt Nam' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 3 | `112025` | Nghị định số 73/2016/NĐ-CP Quy định chi tiết thi hành Luật kinh doanh bảo hiểm và Luật sửa đổi, bổ sung một số điều của Luật kinh doanh bảo hiểm | Nghị định | Chính phủ | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Chính phủ' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 4 | `169221` | Thông tư số 43/2024/TT-NHNN sửa đổi, bổ sung một số điều của Thông tư số 01/2014/TT-NHNN ngày 10 tháng 12 năm 2014 của Thống đốc Ngân hàng Nhà nước Việt Nam hướng dẫn việc tổ chức thực hiện hoạt đọng quản lý dự trữ ngoại hối nhà nước. | Thông tư | Ngân hàng Nhà nước Việt Nam | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Ngân hàng Nhà nước Việt Nam' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 5 | `163441` | Nghị định số 46/2023/NĐ-CP Quy định chi tiết thi hành một số điều của Luật Kinh doanh bảo hiểm | Nghị định | Chính phủ | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Chính phủ' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 6 | `168220` | Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | Thông tư | Ngân hàng Nhà nước Việt Nam | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Ngân hàng Nhà nước Việt Nam' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 7 | `174218` | Thông tư số 62/2024/TT-NHNN Quy định điều kiện, hồ sơ, thủ tục chấp thuận việc tổ chức lại ngân hàng thương mại, tổ chức tín dụng phi ngân hàng | Thông tư | Ngân hàng Nhà nước Việt Nam | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Ngân hàng Nhà nước Việt Nam' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 8 | `117310` | Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | Thông tư | Ngân hàng Nhà nước Việt Nam | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Ngân hàng Nhà nước Việt Nam' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 9 | `112924` | Thông tư số 105/2016/TT-BTC Hướng dẫn hoạt động đầu tư gián tiếp ra nước ngoài của tổ chức kinh doanh chứng khoán, quỹ đầu tư chứng khoán, công ty đầu tư chứng khoán và doanh nghỉệp kinh doanh bảo hỉểm | Thông tư | Bộ Tài chính | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Bộ Tài chính' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 10 | `166269` | Luật Hợp tác xã số 17/2023/QH15 | Luật | Quốc hội | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Quốc hội' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 11 | `6e689cd0-6f81-11f1-94d6-fd5d6d5ff793` | Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Văn bản hợp nhất | Ngân hàng Nhà nước Việt Nam | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Ngân hàng Nhà nước Việt Nam' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 12 | `185630` | Thông tư số 63/2025/TT-NHNN Sửa đổi, bổ sung một số điều của một số Thông tư về quỹ tín dụng nhân dân | Thông tư | Ngân hàng Nhà nước Việt Nam | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Ngân hàng Nhà nước Việt Nam' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 13 | `173695` | Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Thông tư | Ngân hàng Nhà nước Việt Nam | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Ngân hàng Nhà nước Việt Nam' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 14 | `95652` | Nghị định số 135/2015/NĐ-CP Quy định về đầu tư gián tiếp ra nước ngoài | Nghị định | Chính phủ | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Chính phủ' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 15 | `25692` | Ngân hàng Nhà nước Việt Nam | Luật | Quốc hội | **EXTERNAL_REQUIREMENT** | Cơ quan ban hành: 'Quốc hội' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật) |
| 16 | `agr_at01` | Quy định nội bộ số 100/QĐ-NHNO-AT về Giao nhận, bảo quản, vận chuyển tiền mặt và tài sản quý Agribank | Quy định nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | **INTERNAL_POLICY** | Cơ quan ban hành: 'Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank)' | Tiêu đề chứa ký hiệu nội bộ Agribank ('QĐ-NHNO' / 'QC-NHNO') |
| 17 | `agr_car02` | Quy định nội bộ số 250/QĐ-NHNO-QLRR về Quản lý tỷ lệ an toàn vốn và định mức rủi ro Agribank | Quy định nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | **INTERNAL_POLICY** | Cơ quan ban hành: 'Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank)' | Tiêu đề chứa ký hiệu nội bộ Agribank ('QĐ-NHNO' / 'QC-NHNO') |
| 18 | `agr_td03` | Quy chế tín dụng nội bộ số 315/QC-NHNO-TD về Phán quyết và Phân cấp ủy quyền cho vay tại Agribank | Quy chế nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | **INTERNAL_POLICY** | Cơ quan ban hành: 'Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank)' | Tiêu đề chứa ký hiệu nội bộ Agribank ('QĐ-NHNO' / 'QC-NHNO') |
| 19 | `agr_fx04` | Quy định nội bộ số 410/QĐ-NHNO-TTNH về Quản lý trạng thái ngoại tệ và giao dịch ngoại hối Agribank | Quy định nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | **INTERNAL_POLICY** | Cơ quan ban hành: 'Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank)' | Tiêu đề chứa ký hiệu nội bộ Agribank ('QĐ-NHNO' / 'QC-NHNO') |
| 20 | `agr_gp05` | Quy chế số 520/QC-NHNO-MANGLUOI về Mở rộng mạng lưới chi nhánh và phòng giao dịch Agribank | Quy chế nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | **INTERNAL_POLICY** | Cơ quan ban hành: 'Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank)' | Tiêu đề chứa ký hiệu nội bộ Agribank ('QĐ-NHNO' / 'QC-NHNO') |
| 21 | `agr_bh06` | Quy định nội bộ số 180/QĐ-NHNO-BH về Mua bảo hiểm rủi ro nghiệp vụ và tài sản Agribank | Quy định nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | **INTERNAL_POLICY** | Cơ quan ban hành: 'Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank)' | Tiêu đề chứa ký hiệu nội bộ Agribank ('QĐ-NHNO' / 'QC-NHNO') |
| 22 | `agr_it07` | Quy chế bảo mật CNTT số 600/QC-NHNO-CNTT về An toàn thông tin và Quản trị dữ liệu AI Agribank | Quy chế nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | **INTERNAL_POLICY** | Cơ quan ban hành: 'Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank)' | Tiêu đề chứa ký hiệu nội bộ Agribank ('QĐ-NHNO' / 'QC-NHNO') |
| 23 | `agr_hr08` | Quy định nội bộ số 88/QĐ-NHNO-NS về Quy hoạch, bổ nhiệm và quản lý nhân sự Agribank | Quy định nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | **INTERNAL_POLICY** | Cơ quan ban hành: 'Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank)' | Tiêu đề chứa ký hiệu nội bộ Agribank ('QĐ-NHNO' / 'QC-NHNO') |
| 24 | `agr_tc09` | Quy chế tài chính số 720/QC-NHNO-TC về Chế độ chi tiêu và mua sắm tài sản nội bộ Agribank | Quy chế nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | **INTERNAL_POLICY** | Cơ quan ban hành: 'Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank)' | Tiêu đề chứa ký hiệu nội bộ Agribank ('QĐ-NHNO' / 'QC-NHNO') |
| 25 | `agr_xln10` | Quy định nội bộ số 390/QĐ-NHNO-XLN về Phân loại nợ và Xử lý nợ xấu tại Agribank | Quy định nội bộ | Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) | **INTERNAL_POLICY** | Cơ quan ban hành: 'Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank)' | Tiêu đề chứa ký hiệu nội bộ Agribank ('QĐ-NHNO' / 'QC-NHNO') |

---

## 4. Kết luận về Khả năng Sẵn sàng Dữ liệu (Data Readiness Conclusion)

- Tập dữ liệu hiện tại chứa đầy đủ **15** văn bản quy định pháp lý bên ngoài (NHNN/Chính phủ) và **10** văn bản quy định/quy chế nội bộ Agribank làm đối ứng.
- Đủ điều kiện bằng chứng thực tế hai phía để tiến hành phân tích Compliance Gap.

COMPLIANCE GAP DATA: READY
