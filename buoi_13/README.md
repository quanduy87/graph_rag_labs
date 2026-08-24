# 🛡️ Wiki Risk Graph (Vibe Coding Lab)

Hệ thống **Wiki Tri Thức Rủi Ro Dạng Đồ Thị (Wiki Risk Graph)** chuyển đổi dữ liệu rủi ro mô phỏng từ định dạng CSV sang Wiki Markdown dùng cho Obsidian Graph View và Knowledge Graph trên Neo4j.

---

## 🏗️ Thư Mục Dự Án

```text
buoi_13/
│
├── data/                       # Dữ liệu seed CSV
│   ├── risk_profiles_seed.csv  # 12 Hồ sơ rủi ro (RuiRo)
│   ├── controls_seed.csv       # 10 Hoạt động kiểm soát (KiemSoat)
│   ├── risk_events_seed.csv    # 12 Sự kiện rủi ro (SuKienRuiRo)
│   └── relationships_seed.csv # 22 Quan hệ (MITIGATES, OBSERVED_AS)
│
├── wiki/                       # Vault Markdown dành cho Obsidian
│   ├── Home.md                 # Trang Dashboard chính
│   ├── risks/                  # Trang Wiki Hồ sơ Rủi ro
│   ├── controls/               # Trang Wiki Kiểm soát
│   └── events/                 # Trang Wiki Sự kiện Rủi ro
│
├── outputs/                    # Kết quả chuẩn hóa và báo cáo
│   ├── entities.csv            # Danh sách Node chuẩn hóa (34 entities)
│   ├── relations.csv           # Danh sách Edge chuẩn hóa (22 relations)
│   └── wiki_validation_report.md # Báo cáo kiểm thử tính toàn vẹn Wiki
│
├── scripts/                    # Các script xử lý Python
│   ├── inspect_data.py         # Bước 1: Kiểm tra & thống kê dữ liệu seed
│   ├── build_entities.py       # Bước 2: Chuẩn hóa Node & Edge
│   ├── build_wiki.py           # Bước 3: Sinh Wiki Markdown & Wikilinks
│   ├── validate_wiki.py        # Bước 4: Kiểm thử tính toàn vẹn Wiki
│   └── load_neo4j.py           # Bước 6: Nạp dữ liệu vào Neo4j (Tùy chọn)
│
├── cypher/                     # Cấu hình & Script cho Neo4j
│   ├── schema.cypher           # Uniqueness Constraints & Indexes
│   └── demo_queries.cypher     # Các câu lệnh Cypher mẫu
│
├── requirements.txt            # Thư viện Python phụ thuộc
└── README.md                   # Hướng dẫn chạy dự án
```

---

## ⚙️ Cài Đặt Môi Trường

1. **Cài đặt thư viện Python**:
   ```bash
   pip install pandas neo4j python-dotenv
   ```

---

## 🚀 Thứ Tự Chạy Dự Án

### Bước 1: Kiểm tra Dữ liệu Seed
```bash
python scripts/inspect_data.py
```
*Kiểm tra số dòng, cột, khóa chính/ngoại, null, duplicate, và orphan reference.*

### Bước 2: Chuẩn hóa Node & Edge
```bash
python scripts/build_entities.py
```
*Tạo `outputs/entities.csv` (34 nodes) và `outputs/relations.csv` (22 edges).*

### Bước 3: Sinh Wiki Markdown cho Obsidian
```bash
python scripts/build_wiki.py
```
*Sinh 35 file Markdown với YAML Frontmatter và Obsidian `[[wikilink]]` trong thư mục `wiki/`.*

### Bước 4: Kiểm thử Tính Toàn Vẹn Wiki
```bash
python scripts/validate_wiki.py
```
*Kiểm tra broken links, duplicate IDs, orphan pages và tạo `outputs/wiki_validation_report.md`.*

### Bước 5: Mở và Xem Đồ Thị Trong Obsidian
1. Mở ứng dụng **Obsidian**.
2. Chọn **Open folder as vault**.
3. Duyệt đến thư mục `wiki/`.
4. Mở trang `Home.md` và bật **Graph View** (`Ctrl + G`).

### Bước 6: Nạp dữ liệu vào Neo4j (Tùy chọn)
1. Tạo file `.env` tại thư mục dự án với thông tin kết nối Neo4j:
   ```env
   NEO4J_URI=bolt://localhost:7687
   NEO4J_USER=neo4j
   NEO4J_PASSWORD=your_password
   NEO4J_DATABASE=neo4j
   ```
2. Chạy script nạp dữ liệu:
   ```bash
   python scripts/load_neo4j.py
   ```
3. Mở **Neo4j Browser** và sử dụng các câu lệnh truy vấn mẫu trong [demo_queries.cypher](file:///c:/Users/quann/agribank-rag/Rag_thuchanh/RAG/graph_rag_labs/buoi_13/cypher/demo_queries.cypher).

---

##  Cấu Trúc Đồ Thị MVP

```text
[ KiemSoat ] ───( MITIGATES )───> [ RuiRo ] ───( OBSERVED_AS )───> [ SuKienRuiRo ]
```
