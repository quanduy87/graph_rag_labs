import os
import sys
import pandas as pd

# Reconfigure stdout for UTF-8 in Windows terminal
sys.stdout.reconfigure(encoding='utf-8')

VALID_REL_TYPES = {
    "THAM_CHIEU",
    "SUA_DOI_BO_SUNG",
    "THAY_THE_BOI",
    "BAN_HANH_BOI",
    "KY_BOI",
    "AP_DUNG_CHO",
    "THUOC_LINH_VUC"
}

DOC_DOC_REL_TYPES = {
    "THAM_CHIEU",
    "SUA_DOI_BO_SUNG",
    "THAY_THE_BOI"
}

DOC_ENTITY_REL_TYPES = {
    "BAN_HANH_BOI",
    "KY_BOI",
    "AP_DUNG_CHO",
    "THUOC_LINH_VUC"
}

def main():
    print("=" * 60)
    print("BƯỚC 6: VALIDATE RELATIONSHIP VÀ TẠO OUTPUT CHÍNH THỨC")
    print("=" * 60)

    # 1. Check Input Files
    raw_rel_csv = "relationships_raw.csv"
    doc_csv = "cleaned_documents.csv"
    entity_csv = "entities.csv"

    for path in [raw_rel_csv, doc_csv, entity_csv]:
        if not os.path.exists(path):
            print(f"[ERROR] Không tìm thấy file input: {path}")
            sys.exit(1)

    df_raw = pd.read_csv(raw_rel_csv)
    df_docs = pd.read_csv(doc_csv)
    df_entities = pd.read_csv(entity_csv)

    print(f"\n[1] Đọc dữ liệu đầu vào thành công:")
    print(f"  - Relationships Raw: {len(df_raw)} dòng")
    print(f"  - Cleaned Documents: {len(df_docs)} văn bản trong corpus")
    print(f"  - Entities:          {len(df_entities)} thực thể")

    # Valid Lookup Sets
    valid_doc_so = set(df_docs['so_ky_hieu'].dropna().astype(str).str.strip().unique())
    valid_entity_canonical = set(df_entities['canonical_name'].dropna().astype(str).str.strip().unique())

    print(f"  -> Số_ký_hiệu văn bản hợp lệ trong corpus: {len(valid_doc_so)}")
    print(f"  -> Canonical Entity hợp lệ trong entities.csv: {len(valid_entity_canonical)}")

    report_records = []
    pass_records = []
    seen_edges = set()

    # 2. Perform Validation
    for idx, row in df_raw.iterrows():
        source = str(row.get('source', '')).strip() if pd.notna(row.get('source')) else ""
        target = str(row.get('target', '')).strip() if pd.notna(row.get('target')) else ""
        rel_type = str(row.get('relationship_type', '')).strip() if pd.notna(row.get('relationship_type')) else ""
        method = str(row.get('method', '')).strip() if pd.notna(row.get('method')) else ""
        confidence = float(row.get('confidence', 1.0)) if pd.notna(row.get('confidence')) else 1.0
        evidence = str(row.get('evidence', '')).strip() if pd.notna(row.get('evidence')) else ""

        reasons = []

        # Check 1: Missing Fields
        if not source:
            reasons.append("MISSING_SOURCE")
        if not target:
            reasons.append("MISSING_TARGET")
        if not rel_type:
            reasons.append("MISSING_REL_TYPE")
        if not evidence:
            reasons.append("MISSING_EVIDENCE")

        # Check 2: Valid Relationship Type
        if rel_type and rel_type not in VALID_REL_TYPES:
            reasons.append(f"INVALID_REL_TYPE ({rel_type})")

        # Check 3: Self-loop
        if source and target and source == target:
            reasons.append("SELF_LOOP")

        # Check 4: Duplicate Edge
        edge_key = (source, target, rel_type)
        if edge_key in seen_edges:
            reasons.append("DUPLICATE_EDGE")
        else:
            if not reasons:
                seen_edges.add(edge_key)

        # Check 5: Source existence in corpus
        if source and source not in valid_doc_so:
            reasons.append(f"SOURCE_DOC_NOT_IN_CORPUS ({source})")

        # Check 6: Target existence
        if target:
            if rel_type in DOC_DOC_REL_TYPES:
                if target not in valid_doc_so:
                    reasons.append(f"TARGET_DOC_NOT_IN_CORPUS ({target})")
            elif rel_type in DOC_ENTITY_REL_TYPES:
                if target not in valid_entity_canonical:
                    reasons.append(f"TARGET_ENTITY_NOT_IN_ENTITIES_CSV ({target})")

        # Decision
        if not reasons:
            status = "PASS"
            reason_str = "OK"
            pass_records.append({
                'source': source,
                'target': target,
                'relationship_type': rel_type,
                'method': method,
                'confidence': confidence,
                'evidence': evidence
            })
        else:
            status = "FAIL"
            reason_str = "; ".join(reasons)

        report_records.append({
            'source': source,
            'target': target,
            'relationship_type': rel_type,
            'status': status,
            'reason': reason_str,
            'method': method,
            'confidence': confidence,
            'evidence': evidence
        })

    df_pass = pd.DataFrame(pass_records)
    df_report = pd.DataFrame(report_records)

    # 3. Save Output Files
    out_pass1 = "ner_kb/relationships.csv"
    out_pass2 = "relationships.csv"
    out_report1 = "ner_kb/validation_report.csv"
    out_report2 = "validation_report.csv"

    os.makedirs("ner_kb", exist_ok=True)
    df_pass.to_csv(out_pass1, index=False, encoding='utf-8-sig')
    df_pass.to_csv(out_pass2, index=False, encoding='utf-8-sig')
    df_report.to_csv(out_report1, index=False, encoding='utf-8-sig')
    df_report.to_csv(out_report2, index=False, encoding='utf-8-sig')

    print(f"\n[3] Đã lưu các file output chính thức:")
    print(f"  - Relationships PASS: {out_pass1}")
    print(f"  - Validation Report:  {out_report1}")

    # 4. Print Statistics & Report
    total_raw = len(df_raw)
    total_pass = len(df_pass)
    total_fail = len(df_report[df_report['status'] == 'FAIL'])

    print("\n" + "=" * 60)
    print("BÁO CÁO THỐNG KÊ BƯỚC 6:")
    print("=" * 60)
    print(f"  - Tổng số quan hệ Raw (đầu vào):    {total_raw}")
    print(f"  - Số quan hệ PASS (đủ điều kiện):  {total_pass}")
    print(f"  - Số quan hệ FAIL (bị lọc ra):     {total_fail}")

    print("\n  - Thống kê quan hệ PASS theo Loai (relationship_type):")
    by_type = df_pass['relationship_type'].value_counts()
    for rtype, count in by_type.items():
        print(f"    + {rtype:<18}: {count} quan hệ PASS")

    print("\n  - Thống kê nguyên nhân FAIL phổ biến (trong validation_report.csv):")
    fail_df = df_report[df_report['status'] == 'FAIL']
    if len(fail_df) > 0:
        fail_reasons = fail_df['reason'].value_counts()
        for r, c in fail_reasons.items():
            print(f"    + {r}: {c} trường hợp")
    else:
        print("    (Không có trường hợp FAIL nào)")

    print("\n  - 10 Mẫu Quan Hệ PASS Đầu Ra (ner_kb/relationships.csv):")
    print("-" * 60)
    sample_df = df_pass.head(10)
    for idx, row in sample_df.iterrows():
        print(f"  [{idx+1:02d}] ({row['source']}) -[:{row['relationship_type']}]-> ({row['target']})")
        print(f"       Method: {row['method']} | Confidence: {row['confidence']}")
        print(f"       Evidence: {repr(row['evidence'][:120])}...")
    print("-" * 60)

    # Check PASS criteria: relationships.csv exists, validation_report.csv exists, and FAIL records are properly excluded from relationships.csv
    pass_criteria = (
        os.path.exists(out_pass1) and
        os.path.exists(out_report1) and
        len(df_pass) > 0 and
        total_fail == len(df_raw) - len(df_pass)
    )

    if pass_criteria:
        print("\n" + "=" * 60)
        print("KẾT QUẢ BƯỚC 6: [PASS]")
        print("Đã hoàn thành Validate Relationship thành công.")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("KẾT QUẢ BƯỚC 6: [FAIL]")
        print("Không đạt điều kiện kiểm tra.")
        print("=" * 60)

if __name__ == "__main__":
    main()
