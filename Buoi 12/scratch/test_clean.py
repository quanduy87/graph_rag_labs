import sys
import pandas as pd
from bs4 import BeautifulSoup

sys.stdout.reconfigure(encoding='utf-8')

metadata = pd.read_csv('metadata.csv')
content = pd.read_csv('content.csv')

print("--- 1. BASIC COUNTS ---")
print(f"Metadata rows: {len(metadata)}, cols: {len(metadata.columns)}")
print(f"Content rows: {len(content)}, cols: {len(content.columns)}")

print("\n--- 2. DUPLICATE IDS ---")
meta_dups = metadata['id'].duplicated().sum()
content_dups = content['id'].duplicated().sum()
print(f"Metadata duplicate IDs: {meta_dups}")
print(f"Content duplicate IDs: {content_dups}")

print("\n--- 3. ID MISMATCHES ---")
meta_ids = set(metadata['id'].astype(str))
content_ids = set(content['id'].astype(str))
mismatch_meta = meta_ids - content_ids
mismatch_content = content_ids - meta_ids
print(f"IDs in metadata but not in content: {len(mismatch_meta)}")
print(f"IDs in content but not in metadata: {len(mismatch_content)}")

print("\n--- 4. MERGING ---")
df = pd.merge(metadata, content, on='id', how='inner')
print(f"Merged dataset rows: {len(df)}")

print("\n--- 5. MISSING VALUES & UNUSUAL VALUES ---")
print("Missing values in metadata columns:")
null_stats = metadata.isnull().sum()
print(null_stats[null_stats > 0])

print("\nChecking empty strings and 'Chưa phân loại':")
for col in metadata.columns:
    empty_str_count = (metadata[col].astype(str).str.strip() == '').sum()
    chuaphanloai_count = (metadata[col].astype(str).str.strip().str.lower() == 'chưa phân loại').sum()
    if empty_str_count > 0 or chuaphanloai_count > 0:
        print(f"Col '{col}': empty strings = {empty_str_count}, 'Chưa phân loại' = {chuaphanloai_count}")

print("\n--- 6. HTML CLEANING ---")
def clean_html(raw_html):
    if pd.isna(raw_html) or not str(raw_html).strip():
        return ''
    soup = BeautifulSoup(str(raw_html), 'html.parser')
    for s in soup(['script', 'style']):
        s.decompose()
    text = soup.get_text(separator='\n')
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    return '\n'.join(lines)

df['content_clean'] = df['content_html'].apply(clean_html)

print(f"Cleaned documents count: {len(df)}")
empty_cleaned = (df['content_clean'].str.strip() == '').sum()
print(f"Empty content_clean count: {empty_cleaned}")

keywords = ['Căn cứ', 'Sửa đổi, bổ sung', 'bãi bỏ', 'thay thế']
print("\nKeyword preservation check:")
for kw in keywords:
    count = df['content_clean'].str.contains(kw, case=False, regex=False).sum()
    print(f"Keyword '{kw}' found in {count}/{len(df)} documents.")

print("\n--- SAMPLE 1 ---")
print("HTML sample (first 200 chars):", repr(df['content_html'].iloc[0][:200]))
print("Clean sample (first 200 chars):", repr(df['content_clean'].iloc[0][:200]))

print("\n--- SAMPLE 2 ---")
print("HTML sample (first 200 chars):", repr(df['content_html'].iloc[1][:200]))
print("Clean sample (first 200 chars):", repr(df['content_clean'].iloc[1][:200]))
