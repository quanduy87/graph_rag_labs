import sys
import re
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')

df = pd.read_csv('cleaned_documents.csv')

# Regex for document numbers in Vietnamese legal texts
# Examples: 01/2014/TT-NHNN, 73/2016/NĐ-CP, 32/2024/QH15, 17/VBHN-BTC, 51/2001/QH10, 02/CT-NHNN, 102/2022/NĐ-CP
# Pattern breakdown:
# - \d{1,4} : document number (e.g. 01, 73, 202)
# - (?:/\d{4}|/VBHN)? : optional year or VBHN tag
# - /[A-Z0-9ĐÁÀẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰa-zA-Z-]+ : acronym of doc type / issuer (e.g. TT-NHNN, NĐ-CP, QH15, BTC)

DOC_NO_PATTERN = re.compile(
    r'\b(\d{1,4}/(?:[0-9]{4}|VBHN)-[A-Z0-9ĐÁÀẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰa-zA-Z-]+|\d{1,4}/[0-9]{4}/[A-Z0-9ĐÁÀẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰa-zA-Z-]+|\d{1,4}/[A-Z0-9ĐÁÀẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰa-zA-Z-]+)\b',
    re.UNICODE
)

TRIGGERS = ['Căn cứ', 'Sửa đổi, bổ sung', 'bãi bỏ', 'thay thế']

print(f"Total documents: {len(df)}")

all_candidates = []

for idx, row in df.iterrows():
    doc_id = row['id']
    source_skh = str(row['so_ky_hieu']).strip() if pd.notna(row['so_ky_hieu']) else ''
    text = str(row['content_clean'])
    
    # Split into sentences or lines
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    for line in lines:
        # Find all doc numbers in this line
        doc_matches = DOC_NO_PATTERN.findall(line)
        if not doc_matches:
            continue
            
        # Check which triggers are in this line
        found_triggers = [t for t in TRIGGERS if t.lower() in line.lower()]
        
        # If no explicit trigger keyword is in line, check if context has legal doc indicators like 'Luật', 'Nghị định', 'Thông tư', 'Quyết định', 'Nghị quyết'
        if not found_triggers:
            if any(term in line for term in ['Luật', 'Nghị định', 'Thông tư', 'Quyết định', 'Nghị quyết', 'Bộ luật', 'Chỉ thị']):
                found_triggers = ['Tham chiếu']
            else:
                found_triggers = ['Ngữ cảnh']
                
        for target in doc_matches:
            target = target.strip(' .,;:()')
            # Filter self reference if target == source_skh
            if target.lower() == source_skh.lower():
                continue
            
            for trig in found_triggers:
                all_candidates.append({
                    'source_id': doc_id,
                    'source_so_ky_hieu': source_skh,
                    'target_so_ky_hieu': target,
                    'trigger': trig,
                    'evidence': line
                })

cand_df = pd.DataFrame(all_candidates)
print(f"Extracted raw candidates: {len(cand_df)}")

# Remove duplicates based on (source_id, target_so_ky_hieu, trigger)
cand_df_dedup = cand_df.drop_duplicates(subset=['source_id', 'target_so_ky_hieu', 'trigger', 'evidence'])
print(f"Deduplicated candidates: {len(cand_df_dedup)}")

print("\n--- Trigger Distribution ---")
print(cand_df_dedup['trigger'].value_counts())

print("\n--- 10 Sample Candidates ---")
for i, r in cand_df_dedup.head(10).iterrows():
    print(f"[{i+1}] Source ({r['source_id']}): {r['source_so_ky_hieu']} -> Target: {r['target_so_ky_hieu']} | Trigger: {r['trigger']}")
    print(f"     Evidence: {r['evidence'][:120]}...\n")
