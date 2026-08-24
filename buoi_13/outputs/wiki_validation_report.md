# 📋 Wiki Validation Report (Báo cáo Kiểm thử Wiki Risk Graph)

##  1. Thống kê tổng quan
- **Tổng số file Markdown**: 35
- **Tổng số Obsidian wikilink**: 81
- **Số liên kết gãy (Broken Wikilinks)**: 0

## 🔍 2. Kết quả kiểm tra tính toàn vẹn (Integrity Checks)
###  Broken Wikilinks: 0 (Tất cả link trỏ đúng trang tồn tại)
###  Trùng lặp Entity ID: 0 (Không có trùng ID)
###  Page ID theo entities.csv: 100% khớp
###  Relation Source & Target: 100% hợp lệ

##  3. Phân tích khoảng trống dữ liệu nghiệp vụ (Data Gaps)
### ⚠️ Rủi ro chưa có Kiểm soát (Unmitigated Risks): 2 [GAP DỮ LIỆU]
- `RR-011` - *Nhà cung cấp công nghệ không đáp ứng cam kết*
- `RR-012` - *Xung đột lợi ích trong mua sắm*
###  Tất cả rủi ro đều có ghi nhận sự kiện thực tế
###  Orphan Pages: 0 (Mọi trang đều có liên kết trong Graph)

---
###  Kết luận phân loại Lỗi vs Data Gap:
1. **Lỗi chương trình (Program Bugs)**: **0** (Tất cả 35 file Markdown và 78 Wikilinks đều chính xác, không gãy).
2. **Khoảng trống dữ liệu gốc (Data Gaps)**: **2 rủi ro chưa có kiểm soát** (`RR-011` và `RR-012`) do dataset `controls_seed.csv` chỉ cung cấp kiểm soát cho RR-001 -> RR-010. Đây là phản ánh đúng thực tế của bộ dữ liệu seed.