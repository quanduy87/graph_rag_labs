import os
import sys
import re
import pandas as pd

# Ensure UTF-8 output encoding for terminal printing
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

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

# Refined regex matching Vietnamese legal document numbers
# Examples: 32/2024/QH15, 73/2016/NĐ-CP, 01/2014/TT-NHNN, 17/VBHN-BTC, 06/2013/PL-UBTVQH13, 02/CT-NHNN
DOC_NO_PATTERN = re.compile(
    r'\b(\d{1,4}/(?:[0-9]{4}/|VBHN-)[A-Z0-9ĐÁÀẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰa-zA-Z-]+|\d{1,4}/[A-Z0-9ĐÁÀẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰa-zA-Z-]+-[A-Z0-9ĐÁÀẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰa-zA-Z-]+)\b',
    re.UNICODE
)

def determine_trigger(text):
    text_lower = text.lower()
    if 'sửa đổi' in text_lower or 'bổ sung' in text_lower:
        return 'Sửa đổi, bổ sung'
    elif 'bãi bỏ' in text_lower or 'hết hiệu lực' in text_lower:
        return 'bãi bỏ'
    elif 'thay thế' in text_lower:
        return 'thay thế'
    elif 'căn cứ' in text_lower:
        return 'Căn cứ'
    else:
        return 'Tham chiếu'

def is_valid_target(target_str):
    target_clean = target_str.strip(' .,;:()')
    if '/' not in target_clean:
        return False
    parts = target_clean.split('/')
    suffix = parts[-1]
    # Suffix must contain letters and not be a clause marker like ĐKHN
    if not re.search(r'[a-zA-ZĐÁÀẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰ]', suffix):
        return False
    if suffix.upper() == 'ĐKHN':
        return False
    return True

def get_context_evidence(lines, line_idx):
    """Build rich evidence passage by expanding context if line is short."""
    current_line = lines[line_idx]
    if len(current_line) >= 120 and (current_line.endswith('.') or current_line.endswith(';')):
        return current_line
    
    start_idx = max(0, line_idx - 2)
    end_idx = min(len(lines), line_idx + 3)
    evidence_text = ' '.join(lines[start_idx:end_idx])
    return evidence_text

def run_step2():
    print("=" * 60)
    print("BƯỚC 2: RULE-BASED CANDIDATE EXTRACTION")
    print("=" * 60)

    # 1. Load input file
    input_path = find_file("cleaned_documents.csv")
    print(f"\n[1] Đọc dữ liệu đầu vào:")
    print(f"  - Input file: {input_path}")
    
    df = pd.read_csv(input_path)
    print(f"  - Số document cần xử lý: {len(df)}")

    # 2. Candidate extraction logic
    print(f"\n[2] Trích xuất candidate bằng Rule/Regex...")
    raw_candidates = []

    for idx, row in df.iterrows():
        doc_id = row['id']
        source_skh = str(row['so_ky_hieu']).strip() if pd.notna(row['so_ky_hieu']) else ''
        content_text = str(row['content_clean']) if pd.notna(row['content_clean']) else ''

        lines = [l.strip() for l in content_text.split('\n') if l.strip()]

        for i, line in enumerate(lines):
            matches = DOC_NO_PATTERN.findall(line)
            if not matches:
                continue

            evidence = get_context_evidence(lines, i)
            trig = determine_trigger(evidence)

            for target in matches:
                target_clean = target.strip(' .,;:()')

                if not is_valid_target(target_clean):
                    continue

                # 5. Filter self-reference
                if source_skh and target_clean.lower() == source_skh.lower():
                    continue

                raw_candidates.append({
                    'source_id': doc_id,
                    'source_so_ky_hieu': source_skh,
                    'target_so_ky_hieu': target_clean,
                    'trigger': trig,
                    'evidence': evidence
                })

    cand_df = pd.DataFrame(raw_candidates)
    print(f"  - Tổng số candidate thô trích xuất được: {len(cand_df)}")

    # Priority mapping for trigger when deduplicating
    trigger_priority = {
        'Sửa đổi, bổ sung': 1,
        'bãi bỏ': 2,
        'thay thế': 3,
        'Căn cứ': 4,
        'Tham chiếu': 5
    }
    cand_df['prio'] = cand_df['trigger'].map(trigger_priority)
    cand_df['evidence_len'] = cand_df['evidence'].str.len()

    # 6. Deduplicate candidates: sort by priority then longest evidence per (source_id, target_so_ky_hieu, trigger)
    cand_df_sorted = cand_df.sort_values(['prio', 'evidence_len'], ascending=[True, False])
    cand_df_dedup = cand_df_sorted.drop_duplicates(subset=['source_id', 'target_so_ky_hieu', 'trigger']).drop(columns=['prio', 'evidence_len'])

    # Sort final dataframe for clean ordering
    cand_df_final = cand_df_dedup.sort_values(['source_id', 'target_so_ky_hieu']).reset_index(drop=True)

    # 8. Save output
    output_filename = "relation_candidates.csv"
    cand_df_final.to_csv(output_filename, index=False, encoding='utf-8-sig')
    print(f"\n[8] Đã lưu output relation_candidates.csv:")
    print(f"  - Saved to: {os.path.abspath(output_filename)}")

    subfolder_output = os.path.join("ner_kb", output_filename)
    if os.path.dirname(subfolder_output):
        os.makedirs(os.path.dirname(subfolder_output), exist_ok=True)
    cand_df_final.to_csv(subfolder_output, index=False, encoding='utf-8-sig')
    print(f"  - Saved to: {os.path.abspath(subfolder_output)}")

    # 9. Statistics
    print(f"\n[9] Thống kê Candidate Extractions:")
    print(f"  - Tổng số candidate (đã loại trùng): {len(cand_df_final)}")
    
    print("\n  - Thống kê số candidate theo Trigger:")
    trigger_counts = cand_df_final['trigger'].value_counts()
    for trig, cnt in trigger_counts.items():
        print(f"    + {trig}: {cnt} candidate")

    print("\n  - 10 Candidates Mẫu:")
    print("-" * 60)
    for i in range(min(10, len(cand_df_final))):
        r = cand_df_final.iloc[i]
        print(f"  Mẫu {i+1}:")
        print(f"    source_id:         {r['source_id']}")
        print(f"    source_so_ky_hieu: {r['source_so_ky_hieu']}")
        print(f"    target_so_ky_hieu: {r['target_so_ky_hieu']}")
        print(f"    trigger:           {r['trigger']}")
        print(f"    evidence:          {r['evidence'][:150]}...")
        print("-" * 60)

    # Verification & PASS/FAIL status
    is_pass = True
    reasons = []

    if not os.path.exists(output_filename):
        is_pass = False
        reasons.append("File relation_candidates.csv không tồn tại.")
    if len(cand_df_final) == 0:
        is_pass = False
        reasons.append("Không trích xuất được candidate nào.")
    
    empty_ev = (cand_df_final['evidence'].str.strip() == '').sum()
    if empty_ev > 0:
        is_pass = False
        reasons.append(f"Có {empty_ev} candidate có evidence bị rỗng.")

    missing_target = 0
    for idx, r in cand_df_final.iterrows():
        if r['target_so_ky_hieu'] not in r['evidence']:
            missing_target += 1
    if missing_target > 0:
        is_pass = False
        reasons.append(f"Có {missing_target} candidate mà target không xuất hiện trong evidence.")

    print("\n" + "=" * 60)
    if is_pass:
        print("KẾT QUẢ BƯỚC 2: [PASS]")
        print("Đã hoàn thành Rule-based Candidate Extraction thành công.")
    else:
        print("KẾT QUẢ BƯỚC 2: [FAIL]")
        for r in reasons:
            print(f"  - {r}")
    print("=" * 60)

if __name__ == '__main__':
    run_step2()
