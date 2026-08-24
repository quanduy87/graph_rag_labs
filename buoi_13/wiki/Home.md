---
id: HOME
type: Dashboard
---

#  Wiki Risk Graph Dashboard

Chào mừng đến với hệ thống **Wiki Risk Graph**. Đây là kho tri thức dạng đồ thị biểu diễn mối quan hệ giữa các **Kiểm soát (Controls)**, **Rủi ro (Risks)**, và **Sự kiện rủi ro (Risk Events)**.

## 📊 Thống kê Tổng quan (Graph Statistics)
- **Tổng số Node (Entities)**: 34
  - 🔴 **Rủi ro (RuiRo)**: 12 trang
  - 🛡️ **Kiểm soát (KiemSoat)**: 10 trang
  - 💥 **Sự kiện rủi ro (SuKienRuiRo)**: 12 trang
- **Tổng số Edge (Relations)**: 22
  - 🔗 `MITIGATES`: 10 quan hệ
  - 🔗 `OBSERVED_AS`: 12 quan hệ

## 📁 Danh mục Wiki Pages

### 🔴 Hồ sơ Rủi ro (Risk Profiles)
- [[RR-001 - Giao dịch chuyển tiền bị hạch toán sai]] - *Giao dịch chuyển tiền bị hạch toán sai* (Cao)
- [[RR-002 - Phê duyệt tín dụng vượt thẩm quyền]] - *Phê duyệt tín dụng vượt thẩm quyền* (Cao)
- [[RR-003 - Giải ngân thiếu hồ sơ bảo đảm]] - *Giải ngân thiếu hồ sơ bảo đảm* (Cao)
- [[RR-004 - Lộ thông tin khách hàng]] - *Lộ thông tin khách hàng* (Cao)
- [[RR-005 - Gián đoạn dịch vụ ngân hàng số]] - *Gián đoạn dịch vụ ngân hàng số* (Cao)
- [[RR-006 - Gian lận giả mạo yêu cầu chuyển tiền]] - *Gian lận giả mạo yêu cầu chuyển tiền* (Cao)
- [[RR-007 - Chậm báo cáo giao dịch đáng ngờ]] - *Chậm báo cáo giao dịch đáng ngờ* (Cao)
- [[RR-008 - Định giá tài sản bảo đảm không chính xác]] - *Định giá tài sản bảo đảm không chính xác* (Cao)
- [[RR-009 - Không phát hiện giao dịch bất thường]] - *Không phát hiện giao dịch bất thường* (Cao)
- [[RR-010 - Sai lệch số liệu báo cáo quản trị]] - *Sai lệch số liệu báo cáo quản trị* (Trung binh)
- [[RR-011 - Nhà cung cấp công nghệ không đáp ứng cam kết]] - *Nhà cung cấp công nghệ không đáp ứng cam kết* (Trung binh)
- [[RR-012 - Xung đột lợi ích trong mua sắm]] - *Xung đột lợi ích trong mua sắm* (Trung binh)

### 🛡️ Hoạt động Kiểm soát (Controls)
- [[KS-001 - Đối soát tự động giao dịch và sổ cái]] - *Đối soát tự động giao dịch và sổ cái* (Detective)
- [[KS-002 - Kiểm tra hạn mức phê duyệt trên hệ thống]] - *Kiểm tra hạn mức phê duyệt trên hệ thống* (Preventive)
- [[KS-003 - Checklist điều kiện giải ngân bắt buộc]] - *Checklist điều kiện giải ngân bắt buộc* (Preventive)
- [[KS-004 - Rà soát quyền truy cập định kỳ]] - *Rà soát quyền truy cập định kỳ* (Preventive)
- [[KS-005 - Kiểm thử khả năng chịu tải và chuyển đổi dự phòng]] - *Kiểm thử khả năng chịu tải và chuyển đổi dự phòng* (Preventive)
- [[KS-006 - Xác thực hai kênh với lệnh chuyển tiền ngoại lệ]] - *Xác thực hai kênh với lệnh chuyển tiền ngoại lệ* (Preventive)
- [[KS-007 - Theo dõi SLA xử lý cảnh báo AML]] - *Theo dõi SLA xử lý cảnh báo AML* (Detective)
- [[KS-008 - Rà soát độc lập định giá tài sản bảo đảm]] - *Rà soát độc lập định giá tài sản bảo đảm* (Detective)
- [[KS-009 - Hiệu chỉnh luật phát hiện giao dịch gian lận]] - *Hiệu chỉnh luật phát hiện giao dịch gian lận* (Preventive)
- [[KS-010 - Đối chiếu dữ liệu nguồn trước khi phát hành báo cáo]] - *Đối chiếu dữ liệu nguồn trước khi phát hành báo cáo* (Detective)

### 💥 Sự kiện Rủi ro (Risk Events)
- [[SK-001 - Sự kiện SK-001 - Risk RR-001]] - *Sai lệch trạng thái giao dịch được phát hiện khi đối soát cuối ngày*
- [[SK-002 - Sự kiện SK-002 - Risk RR-002]] - *Hồ sơ tín dụng được phê duyệt vượt hạn mức của người phê duyệt*
- [[SK-003 - Sự kiện SK-003 - Risk RR-003]] - *Giải ngân trước khi hoàn thiện chứng từ bảo đảm*
- [[SK-004 - Sự kiện SK-004 - Risk RR-004]] - *Tài khoản có quyền truy cập dữ liệu vượt phạm vi công việc*
- [[SK-005 - Sự kiện SK-005 - Risk RR-005]] - *Dịch vụ ngân hàng số gián đoạn trong giờ cao điểm*
- [[SK-006 - Sự kiện SK-006 - Risk RR-006]] - *Yêu cầu chuyển tiền giả mạo được xử lý trước khi bị thu hồi*
- [[SK-007 - Sự kiện SK-007 - Risk RR-007]] - *Báo cáo giao dịch đáng ngờ nộp quá hạn nội bộ*
- [[SK-008 - Sự kiện SK-008 - Risk RR-008]] - *Rà soát phát hiện giá trị tài sản bảo đảm đã hết hiệu lực*
- [[SK-009 - Sự kiện SK-009 - Risk RR-009]] - *Giao dịch bất thường chỉ bị phát hiện sau khi khách hàng khiếu nại*
- [[SK-010 - Sự kiện SK-010 - Risk RR-010]] - *Báo cáo quản trị sử dụng dữ liệu nguồn chưa đối chiếu*
- [[SK-011 - Sự kiện SK-011 - Risk RR-011]] - *Nhà cung cấp chậm khôi phục dịch vụ so với SLA*
- [[SK-012 - Sự kiện SK-012 - Risk RR-012]] - *Kiểm tra sau mua sắm phát hiện thiếu kê khai xung đột lợi ích*

##  Ví dụ đường đi liên kết trong Obsidian
```text
[[KS-001 - Đối soát tự động giao dịch và sổ cái]]
   └── MITIGATES ──> [[RR-001 - Giao dịch chuyển tiền bị hạch toán sai]]
                        └── OBSERVED_AS ──> [[SK-001 - Sự kiện SK-001 - Risk RR-001]]
```