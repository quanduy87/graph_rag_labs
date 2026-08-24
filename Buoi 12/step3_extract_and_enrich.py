import os
import sys
import json
import time
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# Ensure UTF-8 output encoding for terminal printing
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

load_dotenv()

def find_file(filename):
    """Find input file in current directory or ner_kb subdirectory."""
    if os.path.exists(filename):
        return filename
    alt_path = os.path.join("ner_kb", filename)
    if os.path.exists(alt_path):
        return alt_path
    parent_path = os.path.join("..", filename)
    if os.path.exists(parent_path):
        return parent_path
    raise FileNotFoundError(f"Cannot find input file: {filename}")

# Pydantic Schemas for Gemini Structured Output
class EntityItem(BaseModel):
    entity: str = Field(description="Tên thực thể (ví dụ: 'Ngân hàng Nhà nước Việt Nam', 'Ngân hàng thương mại', 'Nguyễn Văn Bình', 'Tín dụng')")
    entity_type: str = Field(description="Loại thực thể, BẮT BUỘC chỉ chọn 1 trong 4 loại: 'CoQuan', 'NguoiKy', 'DoiTuongApDung', 'LinhVuc'")
    confidence: float = Field(default=0.85, description="Mức độ tin cậy từ 0.70 đến 0.98 dựa trên bằng chứng")
    evidence: str = Field(description="Cụm từ hoặc câu trích từ nội dung văn bản làm bằng chứng trực tiếp cho thực thể này")

class DocumentEnrichment(BaseModel):
    co_quan_ban_hanh: str = Field(default="", description="Cơ quan ban hành văn bản nếu chưa rõ")
    nguoi_ky: str = Field(default="", description="Họ tên người ký văn bản nếu chưa rõ")
    linh_vuc: str = Field(default="", description="Lĩnh vực pháp lý chính (ví dụ: 'Tín dụng', 'Bảo hiểm', 'Kiểm toán', 'Quản lý ngoại hối', 'Chứng khoán'...)")
    doi_tuong_ap_dung_list: list[str] = Field(default_factory=list, description="Danh sách đối tượng áp dụng/chịu sự điều chỉnh")
    entities: list[EntityItem] = Field(default_factory=list, description="Danh sách thực thể trích xuất kèm bằng chứng")

def is_invalid_value(val):
    if pd.isna(val):
        return True
    s = str(val).strip().lower()
    return s == '' or s == 'chưa phân loại' or s == 'nan' or s == 'none'

def call_gemini_with_retry(client, prompt, max_retries=3):
    """Call Gemini API using active Flash models with automatic fallback and retry."""
    models_to_try = ['gemini-flash-latest', 'gemini-3.5-flash-lite', 'gemini-3.1-flash-lite', 'gemini-3.6-flash']
    
    last_err = None
    for model_name in models_to_try:
        for attempt in range(max_retries):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type='application/json',
                        response_schema=DocumentEnrichment,
                        temperature=0.1
                    )
                )
                return json.loads(response.text)
            except Exception as e:
                last_err = e
                err_str = str(e)
                if '429' in err_str or 'RESOURCE_EXHAUSTED' in err_str or '503' in err_str:
                    time.sleep(3 * (attempt + 1))
                else:
                    break  # Try next model if non-retriable
    raise RuntimeError(f"API Error: {last_err}")

def run_step3():
    print("=" * 60)
    print("BƯỚC 3: ENTITY EXTRACTION VÀ METADATA ENRICHMENT BẰNG GEMINI")
    print("=" * 60)

    input_path = find_file("cleaned_documents.csv")
    print(f"\n[1] Đọc dữ liệu đầu vào: {input_path}")
    df = pd.read_csv(input_path)
    total_docs = len(df)
    print(f"  - Số document cần xử lý: {total_docs}")

    client = genai.Client()

    successful_docs = 0
    failed_docs = 0
    errors_list = []
    enriched_count = 0
    
    extracted_entities = []
    enriched_rows = []
    examples_before_after = []

    print("\n[2] Bắt đầu trích xuất Gemini API cho tất cả 30 văn bản...", flush=True)

    for idx, row in df.iterrows():
        doc_id = row['id']
        title = str(row['title']) if pd.notna(row['title']) else ''
        skh = str(row['so_ky_hieu']) if pd.notna(row['so_ky_hieu']) else ''
        cq_raw = row['co_quan_ban_hanh']
        nk_raw = row['nguoi_ky']
        lv_raw = row['linh_vuc']
        content_text = str(row['content_clean']) if pd.notna(row['content_clean']) else ''
        content_snippet = content_text[:3500]

        prompt = f"""
Bạn là chuyên gia phân tích văn bản pháp luật Việt Nam.
Hãy trích xuất thực thể và làm giàu metadata cho văn bản pháp luật sau:

THÔNG TIN VĂN BẢN:
- ID: {doc_id}
- Số ký hiệu: {skh}
- Tiêu đề: {title}
- Cơ quan ban hành (metadata gốc): {cq_raw}
- Người ký (metadata gốc): {nk_raw}
- Lĩnh vực (metadata gốc): {lv_raw}

NỘI DUNG VĂN BẢN (trích đoạn):
{content_snippet}

YÊU CẦU:
1. Trích xuất các thực thể thuộc 4 loại: 'CoQuan', 'NguoiKy', 'DoiTuongApDung', 'LinhVuc'.
2. MỖI THỰC THỂ BẮT BUỘC PHẢI CÓ EVIDENCE (trích đoạn bằng chứng chứa thực thể từ nội dung văn bản). Nếu KHÔNG CÓ BẰNG CHỨNG trong văn bản, KHÔNG ĐƯỢC tạo thực thể đó.
3. Bổ sung 'co_quan_ban_hanh', 'nguoi_ky', 'linh_vuc' nếu metadata gốc bị thiếu (null/rỗng) hoặc là 'Chưa phân loại'.
4. Liệt kê danh sách các đối tượng áp dụng vào 'doi_tuong_ap_dung_list'.
"""

        try:
            res_data = call_gemini_with_retry(client, prompt)
            successful_docs += 1
            print(f"  + Doc {idx+1}/{total_docs} (ID: {doc_id}): Thành công", flush=True)

            # Metadata enrichment logic
            cq_enriched = cq_raw
            if is_invalid_value(cq_raw) and res_data.get('co_quan_ban_hanh'):
                cq_enriched = res_data['co_quan_ban_hanh']

            nk_enriched = nk_raw
            if is_invalid_value(nk_raw) and res_data.get('nguoi_ky'):
                nk_enriched = res_data['nguoi_ky']

            lv_enriched = lv_raw
            if is_invalid_value(lv_raw) and res_data.get('linh_vuc'):
                lv_enriched = res_data['linh_vuc']

            dt_list = res_data.get('doi_tuong_ap_dung_list', [])
            dt_str = "; ".join(dt_list) if isinstance(dt_list, list) else str(dt_list)

            is_doc_enriched = (
                (is_invalid_value(cq_raw) and not is_invalid_value(cq_enriched)) or
                (is_invalid_value(nk_raw) and not is_invalid_value(nk_enriched)) or
                (is_invalid_value(lv_raw) and not is_invalid_value(lv_enriched)) or
                bool(dt_str)
            )

            if is_doc_enriched:
                enriched_count += 1

            if len(examples_before_after) < 5:
                examples_before_after.append({
                    'id': doc_id,
                    'title': title[:50],
                    'co_quan_goc': cq_raw,
                    'co_quan_enriched': cq_enriched,
                    'nguoi_ky_goc': nk_raw,
                    'nguoi_ky_enriched': nk_enriched,
                    'linh_vuc_goc': lv_raw,
                    'linh_vuc_enriched': lv_enriched,
                    'doi_tuong_ap_dung': dt_str[:80] + '...' if len(dt_str) > 80 else dt_str
                })

            row_dict = row.to_dict()
            row_dict['co_quan_ban_hanh'] = cq_enriched
            row_dict['nguoi_ky'] = nk_enriched
            row_dict['linh_vuc'] = lv_enriched
            row_dict['doi_tuong_ap_dung'] = dt_str
            row_dict['is_enriched'] = is_doc_enriched
            enriched_rows.append(row_dict)

            # Process extracted entities
            raw_entities = res_data.get('entities', [])
            for ent in raw_entities:
                e_name = str(ent.get('entity', '')).strip()
                e_type = str(ent.get('entity_type', '')).strip()
                e_conf = float(ent.get('confidence', 0.85))
                e_ev = str(ent.get('evidence', '')).strip()

                if not e_ev or not e_name:
                    continue

                if e_type not in ['CoQuan', 'NguoiKy', 'DoiTuongApDung', 'LinhVuc']:
                    continue

                extracted_entities.append({
                    'doc_id': doc_id,
                    'entity': e_name,
                    'entity_type': e_type,
                    'source': 'content_clean',
                    'method': 'gemini',
                    'confidence': round(e_conf, 2),
                    'evidence': e_ev
                })

        except Exception as err:
            failed_docs += 1
            err_msg = f"Doc ID {doc_id}: {str(err)}"
            errors_list.append(err_msg)
            print(f"  ! Doc {idx+1}/{total_docs} (ID: {doc_id}): THẤT BẠI - {err_msg}", flush=True)

            row_dict = row.to_dict()
            row_dict['doi_tuong_ap_dung'] = ""
            row_dict['is_enriched'] = False
            enriched_rows.append(row_dict)

        # Short pause between calls
        time.sleep(1)

    # Convert to DataFrames
    entities_df = pd.DataFrame(extracted_entities)
    enriched_df = pd.DataFrame(enriched_rows)

    # Deduplicate in extracted_entities_raw
    if not entities_df.empty:
        entities_df = entities_df.drop_duplicates(subset=['doc_id', 'entity', 'entity_type', 'evidence']).reset_index(drop=True)

    # Save Output 1: extracted_entities_raw.csv
    ent_filename = "extracted_entities_raw.csv"
    entities_df.to_csv(ent_filename, index=False, encoding='utf-8-sig')
    sub_ent = os.path.join("ner_kb", ent_filename)
    if os.path.dirname(sub_ent):
        os.makedirs(os.path.dirname(sub_ent), exist_ok=True)
    entities_df.to_csv(sub_ent, index=False, encoding='utf-8-sig')

    # Save Output 2: enriched_metadata.csv
    enr_filename = "enriched_metadata.csv"
    enriched_df.to_csv(enr_filename, index=False, encoding='utf-8-sig')
    sub_enr = os.path.join("ner_kb", enr_filename)
    if os.path.dirname(sub_enr):
        os.makedirs(os.path.dirname(sub_enr), exist_ok=True)
    enriched_df.to_csv(sub_enr, index=False, encoding='utf-8-sig')

    print(f"\n[3] Đã lưu 2 file output bắt buộc:")
    print(f"  - {os.path.abspath(ent_filename)}")
    print(f"  - {os.path.abspath(enr_filename)}")

    # 13. Statistics Report
    print(f"\n[4] BÁO CÁO THỐNG KÊ:")
    print(f"  - Số document xử lý thành công: {successful_docs}/{total_docs}")
    print(f"  - Số document thất bại:         {failed_docs}/{total_docs}")
    print(f"  - Số giá trị metadata được làm giàu/bổ sung: {enriched_count} document")
    
    print("\n  - Số lượng Entity theo loại:")
    if not entities_df.empty:
        type_counts = entities_df['entity_type'].value_counts()
        for etype, cnt in type_counts.items():
            print(f"    + {etype}: {cnt} entity")
        print(f"    -> TỔNG SỐ ENTITY: {len(entities_df)}")
    else:
        print("    + Không có entity nào được tạo.")

    print("\n  - 5 Ví dụ Metadata Gốc so với Metadata Làm giàu:")
    print("-" * 60)
    for i, ex in enumerate(examples_before_after):
        print(f"  Ví dụ {i+1} (ID: {ex['id']}):")
        print(f"    CoQuan:   Gốc = [{ex['co_quan_goc']}]  --> Enriched = [{ex['co_quan_enriched']}]")
        print(f"    NguoiKy:  Gốc = [{ex['nguoi_ky_goc']}]  --> Enriched = [{ex['nguoi_ky_enriched']}]")
        print(f"    LinhVuc:  Gốc = [{ex['linh_vuc_goc']}]  --> Enriched = [{ex['linh_vuc_enriched']}]")
        print(f"    Đối tượng áp dụng: {ex['doi_tuong_ap_dung']}")
        print("-" * 60)

    if errors_list:
        print("\n  - Danh sách lỗi:")
        for err in errors_list:
            print(f"    ! {err}")
    else:
        print("\n  - Danh sách lỗi: Không có lỗi nào.")

    # PASS / FAIL Verification
    is_pass = True
    reasons = []

    if not os.path.exists(ent_filename) or not os.path.exists(enr_filename):
        is_pass = False
        reasons.append("File output bắt buộc không tồn tại.")
    if len(enriched_df) != total_docs:
        is_pass = False
        reasons.append(f"Mất document trong enriched_metadata.csv: {len(enriched_df)} / {total_docs}")
    if entities_df.empty:
        is_pass = False
        reasons.append("extracted_entities_raw.csv bị rỗng.")
    else:
        empty_ev_count = (entities_df['evidence'].str.strip() == '').sum()
        if empty_ev_count > 0:
            is_pass = False
            reasons.append(f"Có {empty_ev_count} entity bị thiếu evidence.")

    print("\n" + "=" * 60)
    if is_pass:
        print("KẾT QUẢ BƯỚC 3: [PASS]")
        print("Đã hoàn thành Entity Extraction và Metadata Enrichment thành công.")
    else:
        print("KẾT QUẢ BƯỚC 3: [FAIL]")
        for r in reasons:
            print(f"  - {r}")
    print("=" * 60)

if __name__ == '__main__':
    run_step3()
