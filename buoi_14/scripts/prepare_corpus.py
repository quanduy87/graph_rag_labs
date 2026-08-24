import os
import sys
import re
import pandas as pd
from bs4 import BeautifulSoup

# Ensure UTF-8 output encoding for console
sys.stdout.reconfigure(encoding='utf-8')

def prepare_corpus():
    """
    Normalizes law corpus from source CSVs (read-only) into buoi_14/data/processed/chunks_normalized.csv.
    """
    # 1. Define paths relative to buoi_14/
    buoi14_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Try finding kb+hops source directory (either in ../buoi 10/kb+hops or ../kb+hops)
    candidates = [
        os.path.abspath(os.path.join(buoi14_dir, "..", "buoi 10", "kb+hops")),
        os.path.abspath(os.path.join(buoi14_dir, "..", "kb+hops")),
    ]
    
    source_dir = None
    for cand in candidates:
        if os.path.exists(cand):
            source_dir = cand
            break
            
    if not source_dir:
        raise FileNotFoundError("Could not locate source data directory kb+hops!")
        
    print(f"[*] Reading source data from: {source_dir}")
    
    meta_path = os.path.join(source_dir, "metadata.csv")
    content_path = os.path.join(source_dir, "content.csv")
    
    # Read source CSVs without modifying them
    df_meta = pd.read_csv(meta_path, encoding='utf-8-sig')
    df_content = pd.read_csv(content_path, encoding='utf-8-sig')
    
    # Create metadata dictionary for fast lookup by id
    meta_dict = df_meta.set_index('id').to_dict(orient='index')
    
    # Regular expressions for legal document structures
    re_chuong = re.compile(r'^(CHƯƠNG|Chương)\s+([0-9IVXLCDM]+)[\.\:]?\s*(.*)', re.IGNORECASE)
    re_muc = re.compile(r'^(MỤC|Mục)\s+([0-9IVXLCDM]+)[\.\:]?\s*(.*)', re.IGNORECASE)
    re_dieu = re.compile(r'^(ĐIỀU|Điều)\s+(\d+)[\.\:]?\s*(.*)', re.IGNORECASE)
    
    chunks = []
    
    for idx, row in df_content.iterrows():
        doc_id = str(row['id'])
        html_raw = str(row['content_html'])
        
        # Extract metadata fields
        doc_meta = meta_dict.get(row['id'], {})
        title = str(doc_meta.get('title', '')) if pd.notnull(doc_meta.get('title')) else ''
        so_ky_hieu = str(doc_meta.get('so_ky_hieu', '')) if pd.notnull(doc_meta.get('so_ky_hieu')) else ''
        doc_type = str(doc_meta.get('loai_van_ban', '')) if pd.notnull(doc_meta.get('loai_van_ban')) else ''
        effective_date = str(doc_meta.get('ngay_co_hieu_luc', '')) if pd.notnull(doc_meta.get('ngay_co_hieu_luc')) else ''
        status = str(doc_meta.get('tinh_trang_hieu_luc', '')) if pd.notnull(doc_meta.get('tinh_trang_hieu_luc')) else ''
        co_quan = str(doc_meta.get('co_quan_ban_hanh', '')) if pd.notnull(doc_meta.get('co_quan_ban_hanh')) else ''
        ngay_ban_hanh = str(doc_meta.get('ngay_ban_hanh', '')) if pd.notnull(doc_meta.get('ngay_ban_hanh')) else ''
        nguoi_ky = str(doc_meta.get('nguoi_ky', '')) if pd.notnull(doc_meta.get('nguoi_ky')) else ''
        
        # Parse HTML content
        soup = BeautifulSoup(html_raw, 'html.parser')
        text_raw = soup.get_text(separator='\n')
        
        # Normalize whitespace & non-breaking space
        text_raw = text_raw.replace('\xa0', ' ')
        lines = [l.strip() for l in text_raw.splitlines() if l.strip()]
        
        current_chuong = ""
        current_muc = ""
        current_article = ""
        article_lines = []
        chunk_counter = 0
        
        def commit_chunk(art_name, art_lines, chuong_name, muc_name):
            nonlocal chunk_counter
            chunk_text = "\n".join(art_lines).strip()
            if not chunk_text:
                return
            chunk_counter += 1
            chunk_id = f"CHUNK_{doc_id}_{chunk_counter:03d}"
            
            # Format text with structural header for retrieval context
            full_text = f"Văn bản: {title} ({so_ky_hieu})\n"
            if chuong_name:
                full_text += f"{chuong_name}\n"
            if muc_name:
                full_text += f"{muc_name}\n"
            full_text += chunk_text

            chunks.append({
                "chunk_id": chunk_id,
                "document_id": doc_id,
                "text": full_text,
                "source_file": "content.csv",
                "title": title,
                "so_ky_hieu": so_ky_hieu,
                "document_type": doc_type,
                "chapter": chuong_name,
                "section": muc_name,
                "article": art_name,
                "clause": "",
                "effective_date": effective_date,
                "status": status,
                "co_quan_ban_hanh": co_quan,
                "ngay_ban_hanh": ngay_ban_hanh,
                "nguoi_ky": nguoi_ky
            })

        for line in lines:
            m_c = re_chuong.match(line)
            if m_c:
                current_chuong = line
                continue
                
            m_m = re_muc.match(line)
            if m_m:
                current_muc = line
                continue
                
            m_d = re_dieu.match(line)
            if m_d:
                if article_lines:
                    commit_chunk(current_article, article_lines, current_chuong, current_muc)
                    article_lines = []
                current_article = line.split('.')[0] if '.' in line else line[:20]
                article_lines.append(line)
            else:
                article_lines.append(line)
                
        if article_lines:
            commit_chunk(current_article, article_lines, current_chuong, current_muc)

    df_chunks = pd.DataFrame(chunks)
    
    # Save output to buoi_14/data/processed/chunks_normalized.csv
    output_dir = os.path.join(buoi14_dir, "data", "processed")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "chunks_normalized.csv")
    df_chunks.to_csv(output_path, index=False, encoding='utf-8-sig')
    
    print(f"\n[+] Successfully saved normalized chunks to: {output_path}")
    
    # Statistics and required outputs
    total_chunks = len(df_chunks)
    total_docs = df_chunks['document_id'].nunique()
    missing_text_count = df_chunks['text'].str.strip().eq('').sum()
    duplicate_chunk_ids = df_chunks['chunk_id'].duplicated().sum()
    
    print("\n" + "="*50)
    print("           CORPUS PREPARATION SUMMARY           ")
    print("="*50)
    print(f"  - Tổng số chunk             : {total_chunks}")
    print(f"  - Số document               : {total_docs}")
    print(f"  - Số chunk thiếu text       : {missing_text_count}")
    print(f"  - Duplicate (chunk_id)      : {duplicate_chunk_ids}")
    print("="*50)
    
    print("\n--- 3 SAMPLE RECORDS ---")
    samples = [0, min(100, total_chunks - 1), min(500, total_chunks - 1)]
    for i, idx in enumerate(samples, 1):
        rec = df_chunks.iloc[idx].to_dict()
        print(f"\n[Sample {i}] Chunk ID: {rec['chunk_id']} | Doc ID: {rec['document_id']} | Article: {rec['article']}")
        print(f"Title   : {rec['title']}")
        print(f"Text    :\n{rec['text'][:250]}...")
        print("-" * 50)

if __name__ == "__main__":
    prepare_corpus()
