import os
import sys
import json
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Reconfigure stdout for UTF-8 in Windows terminal
sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

def classify_ambiguous_candidate_gemini(client, source_doc: str, target_doc: str, trigger: str, evidence: str) -> tuple[str, str, float]:
    """
    Call Gemini to classify ambiguous doc-doc candidate triggers ('thay thế', 'bãi bỏ').
    Returns (relationship_type, method, confidence)
    """
    prompt = f"""Bạn là chuyên gia phân tích pháp lý Việt Nam.
Hãy xác định mối quan hệ chính xác giữa Văn bản ban hành/nguồn ({source_doc}) và Văn bản được nhắc đến ({target_doc}) dựa trên trích dẫn (evidence):

Đoạn trích dẫn (evidence):
"{evidence}"

Từ khóa phát hiện (trigger): "{trigger}"

Quy tắc phân loại:
1. "THAY_THE_BOI": Nếu văn bản nguồn THAY THẾ TOÀN BỘ hoặc BÃI BỎ TOÀN BỘ văn bản được nhắc đến (toàn bộ văn bản hết hiệu lực).
2. "SUA_DOI_BO_SUNG": Nếu văn bản nguồn chỉ sửa đổi, bổ sung, bãi bỏ/thay thế MỘT SỐ ĐIỀU, KHOẢN, ĐIỂM, PHỤ LỤC của văn bản được nhắc đến.
3. "THAM_CHIEU": Nếu văn bản nguồn chỉ dẫn chiếu, căn cứ, viện dẫn văn bản được nhắc đến.

Trả về duy nhất JSON có cấu trúc:
{{"relationship_type": "THAY_THE_BOI" | "SUA_DOI_BO_SUNG" | "THAM_CHIEU", "explanation": "lý do ngắn"}}
"""

    models_to_try = [
        "gemini-flash-latest",
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
        "gemini-3.6-flash"
    ]

    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.0
                )
            )
            res_json = json.loads(response.text.strip())
            rel_type = res_json.get("relationship_type", "").strip()
            if rel_type in ["THAY_THE_BOI", "SUA_DOI_BO_SUNG", "THAM_CHIEU"]:
                return rel_type, f"gemini_{model_name}", 0.95
        except Exception as e:
            continue

    # Fallback heuristic if API fails or quota exceeded
    ev_lower = evidence.lower()
    if "thay thế toàn bộ" in ev_lower or "thay thế thông tư" in ev_lower or "thay thế quyết định" in ev_lower or "thay thế nghị định" in ev_lower or "thay thế luật" in ev_lower or "bãi bỏ thông tư" in ev_lower or "bãi bỏ quyết định" in ev_lower:
        return "THAY_THE_BOI", "rule_fallback", 0.90
    elif "sửa đổi" in ev_lower or "bổ sung" in ev_lower or "phụ lục" in ev_lower or "khoản" in ev_lower or "điều" in ev_lower:
        return "SUA_DOI_BO_SUNG", "rule_fallback", 0.90
    else:
        return "THAM_CHIEU", "rule_fallback", 0.85

def main():
    print("=" * 60)
    print("BƯỚC 5: RELATIONSHIP EXTRACTION (QUAN HỆ VĂN BẢN VÀ ENTITY)")
    print("=" * 60)

    # 1. Check Input Files
    doc_csv = "cleaned_documents.csv"
    cand_csv = "relation_candidates.csv"
    entity_csv = "entities.csv"
    meta_csv = "enriched_metadata.csv"

    for path in [doc_csv, cand_csv, entity_csv, meta_csv]:
        if not os.path.exists(path):
            print(f"[ERROR] Không tìm thấy file input: {path}")
            sys.exit(1)

    df_docs = pd.read_csv(doc_csv)
    df_cands = pd.read_csv(cand_csv)
    df_entities = pd.read_csv(entity_csv)
    df_meta = pd.read_csv(meta_csv)

    print(f"\n[1] Đã đọc dữ liệu thành công:")
    print(f"  - Cleaned Documents: {len(df_docs)} dòng")
    print(f"  - Candidates:         {len(df_cands)} dòng")
    print(f"  - Entities:           {len(df_entities)} dòng")
    print(f"  - Enriched Metadata:  {len(df_meta)} dòng")

    # Mapping doc_id to so_ky_hieu
    doc_id_to_so = dict(zip(df_docs['id'].astype(str), df_docs['so_ky_hieu'].astype(str)))

    # Set up Gemini Client for ambiguous candidate classification
    api_key = os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key) if api_key else None

    relationships = []

    # =========================================================
    # PART 1: Document -> Document Relationships
    # =========================================================
    print(f"\n[2] Đang xử lý Document -> Document Relationships ({len(df_cands)} candidates)...")

    for idx, row in df_cands.iterrows():
        source_so = str(row.get('source_so_ky_hieu', '')).strip()
        target_so = str(row.get('target_so_ky_hieu', '')).strip()
        trigger = str(row.get('trigger', '')).strip()
        evidence = str(row.get('evidence', '')).strip() if pd.notna(row.get('evidence')) else ""

        if not source_so or not target_so or not evidence:
            continue

        # Prevent self-loop
        if source_so == target_so:
            continue

        rel_type = ""
        method = "rule_trigger"
        confidence = 1.0

        if trigger == "Sửa đổi, bổ sung":
            rel_type = "SUA_DOI_BO_SUNG"
        elif trigger in ["Căn cứ", "Tham chiếu"]:
            rel_type = "THAM_CHIEU"
        elif trigger in ["thay thế", "bãi bỏ"]:
            # Call Gemini on ambiguous context
            if client:
                rel_type, method, confidence = classify_ambiguous_candidate_gemini(
                    client, source_so, target_so, trigger, evidence
                )
            else:
                ev_l = evidence.lower()
                if "bãi bỏ thông tư" in ev_l or "thay thế thông tư" in ev_l or "bãi bỏ quyết định" in ev_l or "thay thế quy định" in ev_l:
                    rel_type = "THAY_THE_BOI"
                else:
                    rel_type = "SUA_DOI_BO_SUNG"
        else:
            rel_type = "THAM_CHIEU"

        # Apply Direction Rule for THAY_THE_BOI: (Document cũ) -[:THAY_THE_BOI]-> (Document mới)
        if rel_type == "THAY_THE_BOI":
            # source_so is the new doc issuing the repeal/replacement; target_so is the old doc being replaced
            real_source = target_so  # Old Doc
            real_target = source_so  # New Doc
        else:
            real_source = source_so
            real_target = target_so

        relationships.append({
            'source': real_source,
            'target': real_target,
            'relationship_type': rel_type,
            'method': method,
            'confidence': confidence,
            'evidence': evidence
        })

    print(f"  -> Đã tạo {len(relationships)} quan hệ Document -> Document.")

    # =========================================================
    # PART 2: Document -> Entity Relationships
    # =========================================================
    print(f"\n[3] Đang xử lý Document -> Entity Relationships từ entities.csv...")
    doc_entity_rel_count = 0

    for idx, row in df_entities.iterrows():
        doc_id = str(row.get('source_doc_id', '')).strip()
        etype = str(row.get('entity_type', '')).strip()
        canonical_name = str(row.get('canonical_name', '')).strip()
        evidence = str(row.get('evidence', '')).strip() if pd.notna(row.get('evidence')) else ""

        if not doc_id or not canonical_name or not evidence:
            continue

        doc_so_ky_hieu = doc_id_to_so.get(doc_id, doc_id)

        rel_type = ""
        if etype == "CoQuan":
            rel_type = "BAN_HANH_BOI"
        elif etype == "NguoiKy":
            rel_type = "KY_BOI"
        elif etype == "DoiTuongApDung":
            rel_type = "AP_DUNG_CHO"
        elif etype == "LinhVuc":
            rel_type = "THUOC_LINH_VUC"

        if rel_type:
            relationships.append({
                'source': doc_so_ky_hieu,
                'target': canonical_name,
                'relationship_type': rel_type,
                'method': str(row.get('method', 'entity_normalization')),
                'confidence': float(row.get('confidence', 1.0)),
                'evidence': evidence
            })
            doc_entity_rel_count += 1

    print(f"  -> Đã tạo {doc_entity_rel_count} quan hệ Document -> Entity.")

    # =========================================================
    # PART 3: Deduplication & Saving Output
    # =========================================================
    df_rels = pd.DataFrame(relationships)
    total_before_dedup = len(df_rels)

    # Filter out empty evidence or missing fields
    df_rels = df_rels[df_rels['source'].str.strip().astype(bool)]
    df_rels = df_rels[df_rels['target'].str.strip().astype(bool)]
    df_rels = df_rels[df_rels['evidence'].str.strip().astype(bool)]

    # Deduplicate edges (source, target, relationship_type)
    df_dedup = df_rels.drop_duplicates(subset=['source', 'target', 'relationship_type']).copy()
    df_dedup.reset_index(drop=True, inplace=True)

    out_file1 = "ner_kb/relationships_raw.csv"
    out_file2 = "relationships_raw.csv"

    os.makedirs("ner_kb", exist_ok=True)
    df_dedup.to_csv(out_file1, index=False, encoding='utf-8-sig')
    df_dedup.to_csv(out_file2, index=False, encoding='utf-8-sig')

    print(f"\n[4] Đã lưu thành công file relationships_raw:")
    print(f"  - {out_file1}")
    print(f"  - {out_file2}")

    # =========================================================
    # PART 4: Reports & Statistics
    # =========================================================
    print("\n" + "=" * 60)
    print("BÁO CÁO THỐNG KÊ BƯỚC 5:")
    print("=" * 60)
    print(f"  - Tổng số Quan hệ thu thập (trước deduplicate): {total_before_dedup}")
    print(f"  - Tổng số Quan hệ duy nhất (sau deduplicate):  {len(df_dedup)}")

    print("\n  - Phân bố số lượng Quan hệ theo Loai (relationship_type):")
    by_type = df_dedup['relationship_type'].value_counts()
    for rtype, count in by_type.items():
        print(f"    + {rtype:<18}: {count} quan hệ")

    print("\n  - 10 Mẫu Quan Hệ Đầu Ra (ner_kb/relationships_raw.csv):")
    print("-" * 60)
    sample_df = df_dedup.head(10)
    for idx, row in sample_df.iterrows():
        print(f"  [{idx+1:02d}] ({row['source']}) -[:{row['relationship_type']}]-> ({row['target']})")
        print(f"       Method: {row['method']} | Confidence: {row['confidence']}")
        print(f"       Evidence: {repr(row['evidence'][:120])}...")
    print("-" * 60)

    # Check PASS criteria
    pass_criteria = (
        os.path.exists(out_file1) and
        len(df_dedup) > 0 and
        set(df_dedup['relationship_type'].unique()).issubset({
            "THAM_CHIEU", "SUA_DOI_BO_SUNG", "THAY_THE_BOI",
            "BAN_HANH_BOI", "KY_BOI", "AP_DUNG_CHO", "THUOC_LINH_VUC"
        })
    )

    if pass_criteria:
        print("\n" + "=" * 60)
        print("KẾT QUẢ BƯỚC 5: [PASS]")
        print("Đã hoàn thành Relationship Extraction thành công.")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("KẾT QUẢ BƯỚC 5: [FAIL]")
        print("Không đạt điều kiện kiểm tra.")
        print("=" * 60)

if __name__ == "__main__":
    main()
