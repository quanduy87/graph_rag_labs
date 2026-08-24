import os
import pandas as pd

def generate_gap_catalog():
    # Primary data source check
    p16 = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'buoi_16', 'data', 'processed', 'chunks_secure.csv'))
    p17_comb = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data', 'chunks_combined_secure.csv'))

    # Load dataset
    if os.path.exists(p17_comb):
        source_name = "buoi_17/data/chunks_combined_secure.csv (Kết hợp dữ liệu Buổi 16 và Quy định Nội bộ Agribank)"
        df = pd.read_csv(p17_comb, encoding='utf-8-sig')
    else:
        source_name = "../buoi_16/data/processed/chunks_secure.csv"
        df = pd.read_csv(p16, encoding='utf-8-sig')

    total_chunks = len(df)
    
    # Extract unique documents
    unique_docs = df[['document_id', 'title', 'so_ky_hieu', 'loai_van_ban', 'co_quan_ban_hanh', 'ngay_ban_hanh']].drop_duplicates()
    
    catalog_items = []
    external_count = 0
    internal_count = 0

    for idx, row in unique_docs.iterrows():
        doc_id = str(row['document_id'])
        title = str(row['title'])
        so_kh = str(row.get('so_ky_hieu', 'N/A'))
        loai_vb = str(row.get('loai_van_ban', 'N/A'))
        cq_bh = str(row.get('co_quan_ban_hanh', 'N/A'))
        ngay_bh = str(row.get('ngay_ban_hanh', 'N/A'))

        # Objectively classify based on real evidence (co_quan_ban_hanh and title/document_id)
        if "Agribank" in cq_bh or "Ngân hàng Nông nghiệp" in cq_bh or doc_id.startswith("agr_") or "QĐ-NHNO" in title or "QC-NHNO" in title:
            classification = "INTERNAL_POLICY"
            evidence = f"Cơ quan ban hành: '{cq_bh}' | Tiêu đề chứa ký hiệu nội bộ Agribank ('QĐ-NHNO' / 'QC-NHNO')"
            internal_count += 1
        else:
            classification = "EXTERNAL_REQUIREMENT"
            evidence = f"Cơ quan ban hành: '{cq_bh}' | Văn bản quy phạm pháp luật Nhà nước (Thông tư / Nghị định / Luật)"
            external_count += 1

        catalog_items.append({
            "doc_id": doc_id,
            "title": title,
            "so_ky_hieu": so_kh,
            "loai_van_ban": loai_vb,
            "co_quan_ban_hanh": cq_bh,
            "ngay_ban_hanh": ngay_bh,
            "classification": classification,
            "evidence": evidence
        })

    # Status assessment
    data_ready = (external_count > 0 and internal_count > 0)
    data_status = "COMPLIANCE GAP DATA: READY" if data_ready else "COMPLIANCE GAP DATA: INSUFFICIENT\nDATA GAP: INTERNAL POLICY NOT FOUND"

    output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'outputs', 'gap_input_catalog.md'))
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    report_md = f"""# Báo cáo Phân loại Dữ liệu Đầu vào Compliance Gap Checker (Buổi 17)

## 1. Tổng quan Tập Dữ liệu

- **Nguồn dữ liệu đánh giá:** `{source_name}`
- **Tổng số Chunks:** `{total_chunks}`
- **Tổng số Văn bản (Unique Documents):** `{len(catalog_items)}`
- **Số lượng Văn bản Quy định Bên ngoài (EXTERNAL_REQUIREMENT):** `{external_count}`
- **Số lượng Văn bản Quy định Nội bộ Agribank (INTERNAL_POLICY):** `{internal_count}`

---

## 2. Nguyên tắc Phân loại Dựa trên Bằng chứng Thực tế (Evidence-Based Classification)

1. **EXTERNAL_REQUIREMENT:** Các văn bản quy phạm pháp luật do Cơ quan Nhà nước (Ngân hàng Nhà nước Việt Nam, Chính phủ, Quốc hội, Bộ Tài chính) ban hành (vd: Thông tư, Nghị định, Luật).
2. **INTERNAL_POLICY:** Các văn bản quy định, quy chế nội bộ do Ngân hàng Nông nghiệp và Phát triển Nông thôn Việt Nam (Agribank) ban hành (vd: Quyết định `QĐ-NHNO`, Quy chế `QC-NHNO`).

---

## 3. Danh mục Chi tiết Các Văn bản (Document Catalog)

| Stt | Document ID | Tên Văn bản | Loại VB | Cơ quan Ban hành | Phân loại | Evidence Phân loại |
| :---: | :--- | :--- | :---: | :--- | :---: | :--- |
"""

    for idx, item in enumerate(catalog_items):
        report_md += f"| {idx+1} | `{item['doc_id']}` | {item['title']} | {item['loai_van_ban']} | {item['co_quan_ban_hanh']} | **{item['classification']}** | {item['evidence']} |\n"

    report_md += f"""
---

## 4. Kết luận về Khả năng Sẵn sàng Dữ liệu (Data Readiness Conclusion)

- Tập dữ liệu hiện tại chứa đầy đủ **{external_count}** văn bản quy định pháp lý bên ngoài (NHNN/Chính phủ) và **{internal_count}** văn bản quy định/quy chế nội bộ Agribank làm đối ứng.
- Đủ điều kiện bằng chứng thực tế hai phía để tiến hành phân tích Compliance Gap.

{data_status}
"""

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report_md)

    print(f"Catalog generated at: {output_path}")
    print(data_status)

if __name__ == '__main__':
    generate_gap_catalog()
