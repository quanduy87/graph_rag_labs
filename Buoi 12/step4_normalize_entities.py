import os
import sys
import unicodedata
import pandas as pd

# Reconfigure stdout for UTF-8 in Windows terminal
sys.stdout.reconfigure(encoding='utf-8')

def normalize_text(text: str) -> str:
    """Trim whitespace, collapse internal spaces, and normalize Unicode to NFC."""
    if not isinstance(text, str) or not text.strip():
        return ""
    # Normalize Unicode NFC
    text = unicodedata.normalize('NFC', text)
    # Collapse multiple spaces
    text = ' '.join(text.split())
    return text

# Controlled Alias Mapping Table
# Key: Normalized (lower/exact) string variant -> Canonical Name
ALIAS_MAP = {
    # CoQuan
    "nhnn": "Ngân hàng Nhà nước Việt Nam",
    "ngân hàng nhà nước": "Ngân hàng Nhà nước Việt Nam",
    "ngân hàng nhà nước việt nam": "Ngân hàng Nhà nước Việt Nam",
    "ngân hàng nhà nước vn": "Ngân hàng Nhà nước Việt Nam",
    "btc": "Bộ Tài chính",
    "bộ tài chính": "Bộ Tài chính",
    "chính phủ": "Chính phủ",
    "quốc hội": "Quốc hội",
    "cục an toàn hệ thống các tổ chức tín dụng": "Cục An toàn hệ thống các tổ chức tín dụng",
    "hiệp hội bảo hiểm việt nam": "Hiệp hội Bảo hiểm Việt Nam",
    "bộ trưởng bộ tài chính": "Bộ Tài chính",
    "ubcknn": "Ủy ban Chứng khoán Nhà nước",
    "ủy ban chứng khoán nhà nước": "Ủy ban Chứng khoán Nhà nước",

    # LinhVuc
    "tín dụng": "Tín dụng",
    "bảo hiểm": "Bảo hiểm",
    "kiểm toán": "Kiểm toán",
    "chứng khoán": "Chứng khoán",
    "chứng khoán và thị trường chứng khoán": "Chứng khoán",
    "chứng khoán và bảo hiểm": "Chứng khoán",
    "kế toán, kiểm toán": "Kiểm toán",
    "quản lý ngoại hối": "Quản lý ngoại hối",
    "phát hành và kho quỹ": "Phát hành và kho quỹ",
    "hợp tác xã": "Hợp tác xã",
    "đầu tư": "Đầu tư",
    "thanh tra, giám sát ngân hàng": "Thanh tra, giám sát ngân hàng",
    "quản lý, giám sát ngân hàng": "Thanh tra, giám sát ngân hàng",
    "quản lý dịch vụ tài chính và các quỹ tài chính": "Quản lý dịch vụ tài chính",
    "thành lập và hoạt động ngân hàng": "Tín dụng",
    "tiền tệ và ngân hàng": "Tín dụng",
    "lao động, tiền lương, tiền công": "Lao động, tiền lương",

    # DoiTuongApDung Common Variants & Standard Title Casing
    "tctd": "Tổ chức tín dụng",
    "tổ chức tín dụng": "Tổ chức tín dụng",
    "tctd phi ngân hàng": "Tổ chức tín dụng phi ngân hàng",
    "tổ chức tín dụng phi ngân hàng": "Tổ chức tín dụng phi ngân hàng",
    "nhtm": "Ngân hàng thương mại",
    "ngân hàng thương mại": "Ngân hàng thương mại",
    "ngân hàng hợp tác xã": "Ngân hàng hợp tác xã",
    "qtdnd": "Quỹ tín dụng nhân dân",
    "quỹ tín dụng nhân dân": "Quỹ tín dụng nhân dân",
    "chi nhánh ngân hàng nước ngoài": "Chi nhánh ngân hàng nước ngoài",
    "doanh nghiệp kiểm toán": "Doanh nghiệp kiểm toán",
    "kiểm toán viên": "Kiểm toán viên",
    "kiểm toán viên hành nghề": "Kiểm toán viên hành nghề",
    "doanh nghiệp kinh doanh bảo hiểm": "Doanh nghiệp kinh doanh bảo hiểm",
    "doanh nghiệp bảo hiểm": "Doanh nghiệp bảo hiểm",
    "quỹ đầu tư chứng khoán": "Quỹ đầu tư chứng khoán",
    "tổ chức kinh doanh chứng khoán": "Tổ chức kinh doanh chứng khoán",
    "công ty đại chúng": "Công ty đại chúng",
    "tổ chức niêm yết": "Tổ chức niêm yết",
    "ngân hàng": "Ngân hàng",
    "doanh nghiệp": "Doanh nghiệp",
    "cơ quan nhà nước": "Cơ quan nhà nước",
    "đơn vị sự nghiệp công lập": "Đơn vị sự nghiệp công lập",
    "đơn vị được kiểm toán": "Đơn vị được kiểm toán",
    "tổ chức nghề nghiệp về kiểm toán": "Tổ chức nghề nghiệp về kiểm toán",
    "công ty đầu tư chứng khoán": "Công ty đầu tư chứng khoán"
}

def get_canonical_name(name: str, etype: str) -> tuple[str, str, float]:
    """
    Returns (canonical_name, method, confidence)
    """
    cleaned = normalize_text(name)
    if not cleaned:
        return "", "invalid", 0.0

    lower_key = cleaned.lower()

    # Rule 1: Check controlled ALIAS_MAP
    if lower_key in ALIAS_MAP:
        return ALIAS_MAP[lower_key], "rule_alias", 1.0

    # Rule 2: Person Name (NguoiKy) -> DO NOT aggressive merge!
    # Just format with standard Title Casing & Unicode NFC
    if etype == "NguoiKy":
        # Keep exact casing if already capitalized, otherwise title-case
        return cleaned, "person_unicode_clean", 1.0

    # Rule 3: DoiTuongApDung lowercase to Title Case standard capitalization if it starts lowercase
    if etype == "DoiTuongApDung":
        # If starts with lowercase, capitalize first letter
        if cleaned[0].islower():
            canonical = cleaned[0].upper() + cleaned[1:]
            return canonical, "case_normalization", 0.95

    # Default fallback: Unicode and whitespace clean
    return cleaned, "unicode_whitespace_clean", 0.90

def main():
    print("=" * 60)
    print("BƯỚC 4: CHUẨN HÓA ENTITY (ENTITY NORMALIZATION)")
    print("=" * 60)

    # 1. Đọc dữ liệu đầu vào
    raw_csv = "extracted_entities_raw.csv"
    meta_csv = "enriched_metadata.csv"

    if not os.path.exists(raw_csv) or not os.path.exists(meta_csv):
        print(f"[ERROR] Không tìm thấy file đầu vào {raw_csv} hoặc {meta_csv}.")
        sys.exit(1)

    df_raw = pd.read_csv(raw_csv)
    df_meta = pd.read_csv(meta_csv)

    print(f"\n[1] Đọc dữ liệu thành công:")
    print(f"  - Extracted Raw Entities: {len(df_raw)} dòng")
    print(f"  - Enriched Metadata:     {len(df_meta)} tài liệu")

    # Accumulate all raw entities
    records = []

    # A. From extracted_entities_raw.csv
    for _, row in df_raw.iterrows():
        doc_id = str(row.get('doc_id', '')).strip()
        entity_name = str(row.get('entity', '')).strip()
        etype = str(row.get('entity_type', '')).strip()
        evidence = str(row.get('evidence', '')).strip() if pd.notna(row.get('evidence')) else ""
        
        if entity_name:
            records.append({
                'original_name': entity_name,
                'entity_type': etype,
                'source_doc_id': doc_id,
                'evidence': evidence,
                'source': 'extracted_raw'
            })

    # B. From enriched_metadata.csv (adding any metadata values as entities if missing)
    for _, row in df_meta.iterrows():
        doc_id = str(row.get('id', '')).strip()
        
        # CoQuan
        cq = str(row.get('co_quan_ban_hanh', '')).strip()
        if cq and cq != "Chưa phân loại" and cq != "nan":
            records.append({
                'original_name': cq,
                'entity_type': 'CoQuan',
                'source_doc_id': doc_id,
                'evidence': f"Metadata gốc/bổ sung của văn bản ID {doc_id}",
                'source': 'metadata'
            })
            
        # NguoiKy
        nk = str(row.get('nguoi_ky', '')).strip()
        if nk and nk != "Chưa phân loại" and nk != "nan":
            records.append({
                'original_name': nk,
                'entity_type': 'NguoiKy',
                'source_doc_id': doc_id,
                'evidence': f"Người ký văn bản ID {doc_id}",
                'source': 'metadata'
            })
            
        # LinhVuc
        lv = str(row.get('linh_vuc', '')).strip()
        if lv and lv != "Chưa phân loại" and lv != "nan":
            records.append({
                'original_name': lv,
                'entity_type': 'LinhVuc',
                'source_doc_id': doc_id,
                'evidence': f"Lĩnh vực của văn bản ID {doc_id}",
                'source': 'metadata'
            })

        # DoiTuongApDung (split list by semicolon if present)
        dt_str = str(row.get('doi_tuong_ap_dung', '')).strip()
        if dt_str and dt_str != "Chưa phân loại" and dt_str != "nan":
            parts = [p.strip() for p in dt_str.split(';') if p.strip()]
            for p in parts:
                records.append({
                    'original_name': p,
                    'entity_type': 'DoiTuongApDung',
                    'source_doc_id': doc_id,
                    'evidence': f"Đối tượng áp dụng từ metadata văn bản ID {doc_id}",
                    'source': 'metadata'
                })

    total_before = len(records)
    print(f"\n[2] Tổng số thực thể trước khi chuẩn hóa: {total_before}")

    # 2. Process & Normalize Entities
    merged_aliases = []
    processed_records = []

    for item in records:
        orig_name = item['original_name']
        etype = item['entity_type']
        
        canonical, method, conf = get_canonical_name(orig_name, etype)
        
        if not canonical:
            continue

        if orig_name != canonical:
            merged_aliases.append({
                'original': orig_name,
                'canonical': canonical,
                'entity_type': etype,
                'method': method
            })

        processed_records.append({
            'entity_type': etype,
            'canonical_name': canonical,
            'original_name': orig_name,
            'source_doc_id': item['source_doc_id'],
            'method': method,
            'confidence': conf,
            'evidence': item['evidence']
        })

    df_processed = pd.DataFrame(processed_records)

    # Deduplicate entities per (entity_type, canonical_name, source_doc_id) while preserving representative evidence & original_name
    df_dedup = df_processed.drop_duplicates(subset=['entity_type', 'canonical_name', 'source_doc_id']).copy()
    
    # Assign Entity IDs
    df_dedup.sort_values(by=['entity_type', 'canonical_name', 'source_doc_id'], inplace=True)
    df_dedup.reset_index(drop=True, inplace=True)
    df_dedup['entity_id'] = [f"ENT_{i+1:05d}" for i in range(len(df_dedup))]

    # Order columns as specified in buoi_12.md
    final_cols = ['entity_id', 'entity_type', 'canonical_name', 'original_name', 'source_doc_id', 'method', 'confidence', 'evidence']
    df_final = df_dedup[final_cols]

    total_after = len(df_final)
    unique_canonical_count = df_final['canonical_name'].nunique()

    # Save outputs
    out_file1 = "ner_kb/entities.csv"
    out_file2 = "entities.csv"
    
    os.makedirs("ner_kb", exist_ok=True)
    df_final.to_csv(out_file1, index=False, encoding='utf-8-sig')
    df_final.to_csv(out_file2, index=False, encoding='utf-8-sig')

    print(f"\n[3] Đã lưu thành công file entities:")
    print(f"  - {out_file1}")
    print(f"  - {out_file2}")

    # 3. Print Statistics & Reports
    print("\n" + "=" * 60)
    print("BÁO CÁO THỐNG KÊ BƯỚC 4:")
    print("=" * 60)
    print(f"  - Tổng thực thể thu thập (trước deduplicate):  {total_before}")
    print(f"  - Tổng số thực thể/bản ghi sau deduplicate:    {total_after}")
    print(f"  - Số lượng Canonical Entity duy nhất:        {unique_canonical_count}")

    print("\n  - Phân bố Canonical Entity duy nhất theo Loại:")
    by_type = df_final.groupby('entity_type')['canonical_name'].nunique()
    for etype, count in by_type.items():
        print(f"    + {etype}: {count} canonical entities")

    print("\n  - Danh sách các Alias tiêu biểu đã được Merge:")
    df_merged = pd.DataFrame(merged_aliases).drop_duplicates(subset=['original', 'canonical'])
    if len(df_merged) > 0:
        for _, row in df_merged.head(15).iterrows():
            print(f"    + '{row['original']}'  -->  '{row['canonical']}' ({row['entity_type']}, method: {row['method']})")
    else:
        print("    (Không có alias nào khác nhau)")

    print("\n  - 10 Mẫu Entity Đầu Ra (ner_kb/entities.csv):")
    print("-" * 60)
    sample_df = df_final.head(10)
    for idx, row in sample_df.iterrows():
        print(f"  [{row['entity_id']}] Type: {row['entity_type']:<15} | Canonical: '{row['canonical_name']}'")
        print(f"       Original: '{row['original_name']}' | Doc ID: {row['source_doc_id']} | Method: {row['method']}")
    print("-" * 60)

    # Check PASS criteria
    pass_criteria = (
        os.path.exists(out_file1) and
        len(df_final) > 0 and
        df_final['canonical_name'].nunique() > 0
    )

    if pass_criteria:
        print("\n" + "=" * 60)
        print("KẾT QUẢ BƯỚC 4: [PASS]")
        print("Đã hoàn thành chuẩn hóa Entity thành công.")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("KẾT QUẢ BƯỚC 4: [FAIL]")
        print("Không đạt điều kiện kiểm tra.")
        print("=" * 60)

if __name__ == "__main__":
    main()
