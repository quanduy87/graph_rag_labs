import os
import sys
import pandas as pd
from bs4 import BeautifulSoup

# Ensure UTF-8 output encoding for terminal printing
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

def find_file(filename):
    """Find file in current directory or ner_kb subdirectory."""
    if os.path.exists(filename):
        return filename
    alt_path = os.path.join("ner_kb", filename)
    if os.path.exists(alt_path):
        return alt_path
    parent_path = os.path.join("..", filename)
    if os.path.exists(parent_path):
        return parent_path
    raise FileNotFoundError(f"Cannot find input file: {filename}")

def clean_html(raw_html):
    """Clean HTML content using BeautifulSoup while preserving text and structure."""
    if pd.isna(raw_html) or not str(raw_html).strip():
        return ""
    soup = BeautifulSoup(str(raw_html), 'html.parser')
    for element in soup(['script', 'style']):
        element.decompose()
    text = soup.get_text(separator='\n')
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    return '\n'.join(lines)

def run_step1():
    print("=" * 60)
    print("BƯỚC 1: KIỂM TRA DỮ LIỆU VÀ LÀM SẠCH HTML")
    print("=" * 60)

    # 1. Read files
    meta_path = find_file("metadata.csv")
    content_path = find_file("content.csv")
    
    print(f"\n[1] Đọc dữ liệu:")
    print(f"  - Metadata file: {meta_path}")
    print(f"  - Content file:  {content_path}")
    
    metadata = pd.read_csv(meta_path)
    content = pd.read_csv(content_path)

    # 2. Row and column counts
    print(f"\n[2] Số dòng và số cột:")
    print(f"  - Metadata: {len(metadata)} dòng, {len(metadata.columns)} cột")
    print(f"  - Content:  {len(content)} dòng, {len(content.columns)} cột")

    # 3. Duplicate IDs
    meta_dups = metadata['id'].duplicated().sum()
    content_dups = content['id'].duplicated().sum()
    print(f"\n[3] Số duplicate ID:")
    print(f"  - Metadata duplicate IDs: {meta_dups}")
    print(f"  - Content duplicate IDs:  {content_dups}")

    # 4. ID Mismatches
    meta_ids = set(metadata['id'].astype(str))
    content_ids = set(content['id'].astype(str))
    only_in_meta = meta_ids - content_ids
    only_in_content = content_ids - meta_ids
    total_mismatch = len(only_in_meta) + len(only_in_content)
    
    print(f"\n[4] Số ID mismatch giữa hai file:")
    print(f"  - Chỉ có trong metadata: {len(only_in_meta)}")
    print(f"  - Chỉ có trong content:  {len(only_in_content)}")
    print(f"  - Tổng số ID mismatch:   {total_mismatch}")

    # 5. Merge datasets
    df = pd.merge(metadata, content, on='id', how='inner')
    print(f"\n[5] Ghép dữ liệu theo id:")
    print(f"  - Số document sau merge: {len(df)}")

    # 6 & 7. Missing values & unusual values statistics
    print(f"\n[6 & 7] Thống kê Missing Values và giá trị chưa chuẩn:")
    print("  --- Missing Values (NULL/NaN) trong metadata ---")
    null_counts = metadata.isnull().sum()
    for col, count in null_counts.items():
        if count > 0:
            print(f"    + {col}: {count}/{len(metadata)} ({count/len(metadata)*100:.1f}%)")

    print("\n  --- Giá trị rỗng và 'Chưa phân loại' ---")
    for col in metadata.columns:
        empty_count = (metadata[col].astype(str).str.strip() == '').sum()
        unclass_count = (metadata[col].astype(str).str.strip().str.lower() == 'chưa phân loại').sum()
        if empty_count > 0 or unclass_count > 0:
            print(f"    + {col}: Chuỗi rỗng = {empty_count}, 'Chưa phân loại' = {unclass_count}")

    # 8 - 11. HTML cleaning and content_clean column
    print(f"\n[8-11] Làm sạch HTML bằng BeautifulSoup và tạo cột content_clean...")
    df['content_clean'] = df['content_html'].apply(clean_html)
    
    empty_clean = (df['content_clean'].str.strip() == '').sum()
    print(f"  - Số document có content_clean rỗng bất thường: {empty_clean}")

    # Legal terms preservation check
    keywords = ['Căn cứ', 'Sửa đổi, bổ sung', 'bãi bỏ', 'thay thế']
    print(f"  - Kiểm tra giữ nguyên cụm từ pháp lý quan trọng:")
    for kw in keywords:
        found_cnt = df['content_clean'].str.contains(kw, case=False, regex=False).sum()
        print(f"    + '{kw}': xuất hiện trong {found_cnt}/{len(df)} văn bản")

    # 12. Save cleaned_documents.csv
    output_filename = "cleaned_documents.csv"
    df.to_csv(output_filename, index=False, encoding='utf-8-sig')
    print(f"\n[12] Đã lưu output chính:")
    print(f"  - Saved to: {os.path.abspath(output_filename)}")

    # Also save to ner_kb/cleaned_documents.csv if subfolder exists or create it
    subfolder_output = os.path.join("ner_kb", output_filename)
    if os.path.dirname(subfolder_output):
        os.makedirs(os.path.dirname(subfolder_output), exist_ok=True)
    df.to_csv(subfolder_output, index=False, encoding='utf-8-sig')
    print(f"  - Saved to: {os.path.abspath(subfolder_output)}")

    # 13. Print samples
    print(f"\n[13] Mẫu so sánh content_html và content_clean (2 mẫu):")
    for i in range(min(2, len(df))):
        doc_id = df['id'].iloc[i]
        title = df['title'].iloc[i]
        raw_snippet = df['content_html'].iloc[i][:180].replace('\n', ' ')
        clean_snippet = df['content_clean'].iloc[i][:180].replace('\n', ' | ')
        print(f"\n  --- MẪU {i+1} (ID: {doc_id}) ---")
        print(f"  Tiêu đề:       {title}")
        print(f"  content_html:  {raw_snippet}...")
        print(f"  content_clean: {clean_snippet}...")

    # Verification & PASS/FAIL status
    is_pass = True
    reasons = []

    if not os.path.exists(output_filename):
        is_pass = False
        reasons.append("File cleaned_documents.csv không tồn tại.")
    if len(df) != len(metadata):
        is_pass = False
        reasons.append(f"Mất id hoặc thiếu document: {len(df)} / {len(metadata)}")
    if empty_clean > 0:
        is_pass = False
        reasons.append(f"Có {empty_clean} document content_clean rỗng bất thường.")

    print("\n" + "=" * 60)
    if is_pass:
        print("KẾT QUẢ BƯỚC 1: [PASS]")
        print("Đã hoàn thành kiểm tra dữ liệu và làm sạch HTML thành công.")
    else:
        print("KẾT QUẢ BƯỚC 1: [FAIL]")
        for r in reasons:
            print(f"  - {r}")
    print("=" * 60)

if __name__ == '__main__':
    run_step1()
