import os
import sys
import json
import re
import glob
import uuid
import pandas as pd
from typing import List, Dict, Any, Optional

try:
    import docx
except ImportError:
    print("Vui lòng cài đặt python-docx: pip install python-docx")
    sys.exit(1)

# Ensure UTF-8 output encoding for Windows terminal
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def parse_and_ingest_docx(
    docx_path: str,
    so_ky_hieu: Optional[str] = None,
    title: Optional[str] = None,
    loai_van_ban: str = "Quyết định",
    co_quan_ban_hanh: str = "Tổng Giám đốc Agribank",
    ngay_ban_hanh: str = "2024",
    document_id: Optional[str] = None,
    allowed_roles: Optional[List[str]] = None,
    target_csv: str = "data/chunks_combined_secure.csv"
) -> int:
    """
    Tự động đọc 1 file Word (.docx), phân tách theo Điều / Chương,
    gán metadata & phân quyền RBAC, sau đó nạp vào CSDL RAG (chunks_combined_secure.csv).
    """
    if not os.path.exists(docx_path):
        print(f"Lỗi: Không tìm thấy file Word tại đường dẫn: {docx_path}")
        return 0

    basename = os.path.splitext(os.path.basename(docx_path))[0]
    
    if not title:
        title = basename.replace("_", " ").replace("-", " ")
        
    if not so_ky_hieu:
        # Try extracting symbol from title or filename (e.g. 100_QD_NHNO)
        match_skh = re.search(r'\d+[/_][A-ZĐa-z0-9\-_]+', basename)
        if match_skh:
            so_ky_hieu = match_skh.group(0).replace("_", "/")
        else:
            so_ky_hieu = f"QD/{basename[:15]}"

    if allowed_roles is None:
        allowed_roles = ["Admin", "Risk_Manager", "Staff"]

    if not document_id:
        doc_prefix = re.sub(r'[^a-zA-Z0-9]', '', so_ky_hieu.lower())
        document_id = f"agr_{doc_prefix[:10]}" if ("NHNO" in so_ky_hieu.upper() or "agr" in docx_path.lower()) else f"doc_{uuid.uuid4().hex[:6]}"

    print(f"--> Đang xử lý file Word: {os.path.basename(docx_path)} (Ký hiệu: {so_ky_hieu})")
    
    try:
        doc = docx.Document(docx_path)
    except Exception as err:
        print(f"Lỗi không mở được file {docx_path}: {err}")
        return 0

    current_chapter = "QUY ĐỊNH CHUNG"
    current_article = "Quy định chung"
    article_chunks = []
    current_text_lines = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue

        # Detect Chapter (Chương I, Chương II...)
        if re.match(r'^(chương|chapter)\s+[ivxlcdm0-9]+', text, re.IGNORECASE):
            current_chapter = text
            continue

        # Detect Article (Điều 1, Điều 2...)
        if re.match(r'^(điều|article)\s+\d+', text, re.IGNORECASE):
            # Save previous article chunk
            if current_text_lines:
                article_chunks.append({
                    "chapter": current_chapter,
                    "article": current_article,
                    "text": "\n".join(current_text_lines)
                })
                current_text_lines = []

            current_article = text
            current_text_lines.append(text)
        else:
            current_text_lines.append(text)

    # Save last chunk
    if current_text_lines:
        article_chunks.append({
            "chapter": current_chapter,
            "article": current_article,
            "text": "\n".join(current_text_lines)
        })

    if not article_chunks:
        full_text = "\n".join([p.text.strip() for p in doc.paragraphs if p.text.strip()])
        if full_text:
            article_chunks.append({
                "chapter": "CHƯƠNG I",
                "article": "Toàn văn quy định",
                "text": full_text
            })

    if not article_chunks:
        print(f"Bỏ qua tệp rỗng: {docx_path}")
        return 0

    # Prepare DataFrame rows according to the 14-column schema
    rows = []
    for idx, c in enumerate(article_chunks):
        chunk_id = f"doc_{document_id}_{idx+1}"
        citation_str = f"[{so_ky_hieu} - {title} | {c['article']} | {chunk_id}]"
        
        row = {
            "chunk_id": chunk_id,
            "document_id": document_id,
            "text": f"Văn bản: {title} (Số ký hiệu: {so_ky_hieu})\n{c['article']}\n{c['text']}",
            "source_file": os.path.basename(docx_path),
            "title": title,
            "so_ky_hieu": so_ky_hieu,
            "loai_van_ban": loai_van_ban,
            "co_quan_ban_hanh": co_quan_ban_hanh,
            "ngay_ban_hanh": ngay_ban_hanh,
            "chapter": c["chapter"],
            "section": "",
            "article": c["article"],
            "citation": citation_str,
            "allowed_roles": json.dumps(allowed_roles, ensure_ascii=False)
        }
        rows.append(row)

    df_new = pd.DataFrame(rows)

    # Append to target CSV file
    os.makedirs(os.path.dirname(target_csv), exist_ok=True)
    file_exists = os.path.exists(target_csv)
    df_new.to_csv(target_csv, mode="a", header=not file_exists, index=False, encoding="utf-8-sig")

    print(f"   -> Đã nạp xong {len(rows)} chunks từ '{os.path.basename(docx_path)}'")
    return len(rows)


def parse_and_ingest_directory(
    dir_path: str,
    allowed_roles: Optional[List[str]] = None,
    target_csv: str = "data/chunks_combined_secure.csv"
) -> Dict[str, int]:
    """
    Tự động quét TOÀN BỘ thư mục chứa nhiều file Word (.docx) và nạp hàng loạt vào CSDL RAG.
    """
    if not os.path.exists(dir_path):
        print(f"Lỗi: Thư mục không tồn tại: {dir_path}")
        return {"files": 0, "chunks": 0}

    docx_files = [
        f for f in glob.glob(os.path.join(dir_path, "**", "*.docx"), recursive=True)
        if not os.path.basename(f).startswith("~$")  # Skip temporary Word lock files
    ]

    if not docx_files:
        print(f"Không tìm thấy file .docx nào trong thư mục: {dir_path}")
        return {"files": 0, "chunks": 0}

    print("=" * 60)
    print(f"🚀 BẮT ĐẦU NẠP HÀNG LOẠT {len(docx_files)} FILE WORD TỪ THƯ MỤC: {dir_path}")
    print("=" * 60)

    total_chunks = 0
    success_files = 0

    for idx, fpath in enumerate(docx_files, start=1):
        print(f"[{idx}/{len(docx_files)}]", end=" ")
        c_count = parse_and_ingest_docx(fpath, allowed_roles=allowed_roles, target_csv=target_csv)
        if c_count > 0:
            success_files += 1
            total_chunks += c_count

    print("=" * 60)
    print(f"🎉 HOÀN THÀNH NẠP HÀNG LOẠT! Tổng số: {success_files}/{len(docx_files)} file | {total_chunks} Chunks vào {target_csv}")
    print("=" * 60)

    return {"files": success_files, "chunks": total_chunks}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("=" * 60)
        print("HƯỚNG DẪN NẠP HÀNG LOẠT NHIỀU FILE WORD (.DOCX) VÀO HỆ THỐNG RAG")
        print("=" * 60)
        print("1. Nạp TOÀN BỘ thư mục chứa nhiều file Word:")
        print("   python scripts/ingest_docx.py <duong_dan_thu_muc>")
        print('   Ví dụ: python scripts/ingest_docx.py "data/word_folder"')
        print("")
        print("2. Nạp 1 file Word cụ thể kèm metadata:")
        print("   python scripts/ingest_docx.py <duong_dan_file_word> <so_ky_hieu> <ten_van_ban>")
        print('   Ví dụ: python scripts/ingest_docx.py "data/Quy_dinh.docx" "999/QĐ-NHNO" "Quy định kho quỹ"')
        print("=" * 60)
    else:
        path_arg = sys.argv[1]
        if os.path.isdir(path_arg):
            parse_and_ingest_directory(path_arg)
        else:
            skh = sys.argv[2] if len(sys.argv) > 2 else None
            doc_title = sys.argv[3] if len(sys.argv) > 3 else None
            parse_and_ingest_docx(path_arg, skh, doc_title)
