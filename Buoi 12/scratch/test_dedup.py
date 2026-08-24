import os
import sys
import re
import pandas as pd

sys.stdout.reconfigure(encoding='utf-8')

df = pd.read_csv('cleaned_documents.csv')

# Regex for matching Vietnamese legal document numbers
# Examples: 32/2024/QH15, 73/2016/NĐ-CP, 01/2014/TT-NHNN, 17/VBHN-BTC, 06/2013/PL-UBTVQH13, 02/CT-NHNN
PATTERN = re.compile(
    r'\b(\d{1,4}/(?:[0-9]{4}/|VBHN-)[A-Z0-9ĐÁÀẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰa-zA-Z-]+|\d{1,4}/[A-Z0-9ĐÁÀẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰa-zA-Z-]+-[A-Z0-9ĐÁÀẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰa-zA-Z-]+)\b',
    re.UNICODE
)

def determine_trigger(line):
    line_lower = line.lower()
    if 'sửa đổi' in line_lower or 'bổ sung' in line_lower:
        return 'Sửa đổi, bổ sung'
    elif 'bãi bỏ' in line_lower or 'hết hiệu lực' in line_lower:
        return 'bãi bỏ'
    elif 'thay thế' in line_lower:
        return 'thay thế'
    elif 'căn cứ' in line_lower:
        return 'Căn cứ'
    else:
        return 'Tham chiếu'

candidates = []

for idx, row in df.iterrows():
    doc_id = row['id']
    source_skh = str(row['so_ky_hieu']).strip() if pd.notna(row['so_ky_hieu']) else ''
    text = str(row['content_clean'])
    
    # Split text into lines/sentences
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    
    for line in lines:
        matches = PATTERN.findall(line)
        if not matches:
            continue
            
        trig = determine_trigger(line)
        
        for target in matches:
            target_clean = target.strip(' .,;:()')
            
            # Check validity of target
            if '/' in target_clean:
                suffix = target_clean.split('/')[-1]
                if not re.search(r'[a-zA-ZĐÁÀẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÉÈẺẼẸÊẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÚÙỦŨỤƯỨỪỬỮỰ]', suffix) or suffix.upper() == 'ĐKHN':
                    continue
            
            # 5. Remove self reference
            if source_skh and target_clean.lower() == source_skh.lower():
                continue
                
            candidates.append({
                'source_id': doc_id,
                'source_so_ky_hieu': source_skh,
                'target_so_ky_hieu': target_clean,
                'trigger': trig,
                'evidence': line
            })

cand_df = pd.DataFrame(candidates)
print(f"Raw candidates count: {len(cand_df)}")

# Option A: Deduplicate by (source_id, target_so_ky_hieu, trigger) keeping longest evidence
cand_df_sorted = cand_df.assign(evidence_len=cand_df['evidence'].str.len()).sort_values('evidence_len', ascending=False)
cand_df_a = cand_df_sorted.drop_duplicates(subset=['source_id', 'target_so_ky_hieu', 'trigger']).drop(columns=['evidence_len'])

print(f"Deduplicated (Option A - source, target, trigger): {len(cand_df_a)}")
print(cand_df_a['trigger'].value_counts())

# Option B: Deduplicate by (source_id, target_so_ky_hieu) keeping highest priority trigger
trigger_priority = {'Sửa đổi, bổ sung': 1, 'bãi bỏ': 2, 'thay thế': 3, 'Căn cứ': 4, 'Tham chiếu': 5}
cand_df['prio'] = cand_df['trigger'].map(trigger_priority)
cand_df_b = cand_df.sort_values(['prio', 'source_id']).drop_duplicates(subset=['source_id', 'target_so_ky_hieu']).drop(columns=['prio'])
print(f"\nDeduplicated (Option B - source, target): {len(cand_df_b)}")
print(cand_df_b['trigger'].value_counts())
