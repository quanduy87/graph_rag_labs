import os
import sys
import re
import json
import pandas as pd
from bs4 import BeautifulSoup, Tag
from typing import List, Dict, Any, Tuple

# Ensure UTF-8 output encoding for Windows console
sys.stdout.reconfigure(encoding='utf-8')

def html_table_to_markdown(table_tag: Tag) -> str:
    """
    Converts an HTML <table> tag into a clean Markdown table string.
    """
    rows = table_tag.find_all("tr")
    if not rows:
        return ""
    
    table_data = []
    for row in rows:
        cells = row.find_all(["th", "td"])
        row_text = [cell.get_text(strip=True).replace("\n", " ") for cell in cells]
        if any(row_text):
            table_data.append(row_text)
            
    if not table_data:
        return ""
        
    max_cols = max(len(r) for r in table_data)
    markdown_lines = []
    
    # Format header row
    header = table_data[0] + [""] * (max_cols - len(table_data[0]))
    markdown_lines.append("| " + " | ".join(header) + " |")
    markdown_lines.append("| " + " | ".join(["---"] * max_cols) + " |")
    
    # Format data rows
    for r in table_data[1:]:
        padded_row = r + [""] * (max_cols - len(r))
        markdown_lines.append("| " + " | ".join(padded_row) + " |")
        
    return "\n".join(markdown_lines)

def clean_html_content(raw_html: str) -> str:
    """
    Cleans raw HTML content:
    - Unwraps outer wrapper tables/divs.
    - Removes header/footer metadata tables (e.g. national emblem, issuing office).
    - Converts HTML content tables into Markdown format.
    - Strips inline styles, scripts, fonts, and empty elements.
    - Preserves structural text flow.
    """
    if not isinstance(raw_html, str) or not raw_html.strip():
        return ""

    soup = BeautifulSoup(raw_html, "html.parser")

    # 1. Remove unwanted script, style, meta tags
    for tag in soup.find_all(["script", "style", "meta", "head", "link"]):
        tag.decompose()

    # 2. Process HTML tables (Remove header metadata tables, convert data tables to Markdown)
    for table in soup.find_all("table"):
        text_content = table.get_text(strip=True)
        # Identify header metadata tables
        is_meta = any(k in text_content for k in [
            "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM",
            "Độc lập - Tự do - Hạnh phúc",
            "Độc lập – Tự do – Hạnh phúc"
        ])
        if is_meta:
            table.decompose()
        else:
            md_table = html_table_to_markdown(table)
            table.replace_with(f"\n\n{md_table}\n\n")

    # 3. Extract text lines and preserve structural headers
    raw_text = soup.get_text(separator="\n")
    clean_lines = []
    
    for line in raw_text.splitlines():
        line_str = line.strip()
        if line_str and not any(meta in line_str for meta in [
            "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM",
            "Độc lập - Tự do - Hạnh phúc"
        ]):
            clean_lines.append(line_str)

    return "\n".join(clean_lines)

# Regex header detectors
def is_chuong_header(line: str) -> bool:
    return bool(re.match(r'^(CHƯƠNG|Chương)\s+[IVXLCDM\d]+', line.strip(), re.IGNORECASE))

def is_muc_header(line: str) -> bool:
    return bool(re.match(r'^(MỤC|Mục)\s+\d+', line.strip(), re.IGNORECASE))

def is_dieu_header(line: str) -> bool:
    return bool(re.match(r'^(ĐIỀU|Điều)\s+\d+\.', line.strip(), re.IGNORECASE))

def parse_hierarchical_chunks(doc_id: str, doc_title: str, clean_text: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Parses cleaned text into hierarchical chunks:
    Document -> Chương -> Mục -> Điều -> Content/Paragraphs/Tables
    Returns:
      - chunks: list of dicts (nodes)
      - relationships: list of dicts (edges: PART_OF, PARENT_OF, NEXT)
    """
    lines = clean_text.splitlines()
    chunks = []
    relationships = []
    
    current_chuong = None
    current_muc = None
    current_dieu = None
    
    chunk_counter = 1
    buffer = []
    
    def finalize_node(header_label: str, c_type: str, parent_node_id: str) -> str:
        nonlocal chunk_counter, buffer
        if not buffer and not header_label:
            return ""
            
        c_id = f"{doc_id}_C{chunk_counter:03d}"
        chunk_counter += 1
        
        content_text = "\n".join(buffer).strip() if buffer else header_label
        
        node = {
            "chunk_id": c_id,
            "doc_id": doc_id,
            "doc_title": doc_title,
            "header": header_label,
            "chunk_type": c_type,
            "chuong": current_chuong["header"] if current_chuong else None,
            "muc": current_muc["header"] if current_muc else None,
            "dieu": current_dieu["header"] if current_dieu else None,
            "parent_id": parent_node_id,
            "content": content_text
        }
        chunks.append(node)
        
        # Link directly to Document root via PART_OF
        relationships.append({
            "source": c_id,
            "target": doc_id,
            "type": "PART_OF"
        })
        
        # Link to immediate parent via PARENT_OF if parent exists
        if parent_node_id and parent_node_id != doc_id:
            relationships.append({
                "source": parent_node_id,
                "target": c_id,
                "type": "PARENT_OF"
            })
            
        buffer = []
        return c_id

    prev_chunk_id = None

    for i, line in enumerate(lines):
        line_str = line.strip()
        if not line_str:
            continue
            
        if is_chuong_header(line_str):
            if buffer:
                p_id = current_dieu["chunk_id"] if current_dieu else (current_muc["chunk_id"] if current_muc else (current_chuong["chunk_id"] if current_chuong else doc_id))
                c_id = finalize_node("", "content", p_id)
                if prev_chunk_id and c_id:
                    relationships.append({"source": prev_chunk_id, "target": c_id, "type": "NEXT"})
                    prev_chunk_id = c_id
            
            c_id = f"{doc_id}_CHUONG_{chunk_counter:02d}"
            chunk_counter += 1
            current_chuong = {"chunk_id": c_id, "header": line_str}
            current_muc = None
            current_dieu = None
            
            node = {
                "chunk_id": c_id,
                "doc_id": doc_id,
                "doc_title": doc_title,
                "header": line_str,
                "chunk_type": "chuong",
                "chuong": line_str,
                "muc": None,
                "dieu": None,
                "parent_id": doc_id,
                "content": line_str
            }
            chunks.append(node)
            relationships.append({"source": c_id, "target": doc_id, "type": "PART_OF"})
            
            if prev_chunk_id:
                relationships.append({"source": prev_chunk_id, "target": c_id, "type": "NEXT"})
            prev_chunk_id = c_id
            
        elif is_muc_header(line_str):
            if buffer:
                p_id = current_dieu["chunk_id"] if current_dieu else (current_muc["chunk_id"] if current_muc else (current_chuong["chunk_id"] if current_chuong else doc_id))
                c_id = finalize_node("", "content", p_id)
                if prev_chunk_id and c_id:
                    relationships.append({"source": prev_chunk_id, "target": c_id, "type": "NEXT"})
                    prev_chunk_id = c_id

            c_id = f"{doc_id}_MUC_{chunk_counter:02d}"
            chunk_counter += 1
            current_muc = {"chunk_id": c_id, "header": line_str}
            current_dieu = None
            p_id = current_chuong["chunk_id"] if current_chuong else doc_id
            
            node = {
                "chunk_id": c_id,
                "doc_id": doc_id,
                "doc_title": doc_title,
                "header": line_str,
                "chunk_type": "muc",
                "chuong": current_chuong["header"] if current_chuong else None,
                "muc": line_str,
                "dieu": None,
                "parent_id": p_id,
                "content": line_str
            }
            chunks.append(node)
            relationships.append({"source": c_id, "target": doc_id, "type": "PART_OF"})
            if p_id != doc_id:
                relationships.append({"source": p_id, "target": c_id, "type": "PARENT_OF"})
            if prev_chunk_id:
                relationships.append({"source": prev_chunk_id, "target": c_id, "type": "NEXT"})
            prev_chunk_id = c_id

        elif is_dieu_header(line_str):
            if buffer:
                p_id = current_dieu["chunk_id"] if current_dieu else (current_muc["chunk_id"] if current_muc else (current_chuong["chunk_id"] if current_chuong else doc_id))
                c_id = finalize_node("", "content", p_id)
                if prev_chunk_id and c_id:
                    relationships.append({"source": prev_chunk_id, "target": c_id, "type": "NEXT"})
                    prev_chunk_id = c_id

            c_id = f"{doc_id}_DIEU_{chunk_counter:02d}"
            chunk_counter += 1
            current_dieu = {"chunk_id": c_id, "header": line_str}
            p_id = current_muc["chunk_id"] if current_muc else (current_chuong["chunk_id"] if current_chuong else doc_id)
            
            node = {
                "chunk_id": c_id,
                "doc_id": doc_id,
                "doc_title": doc_title,
                "header": line_str,
                "chunk_type": "dieu",
                "chuong": current_chuong["header"] if current_chuong else None,
                "muc": current_muc["header"] if current_muc else None,
                "dieu": line_str,
                "parent_id": p_id,
                "content": line_str
            }
            chunks.append(node)
            relationships.append({"source": c_id, "target": doc_id, "type": "PART_OF"})
            if p_id != doc_id:
                relationships.append({"source": p_id, "target": c_id, "type": "PARENT_OF"})
            if prev_chunk_id:
                relationships.append({"source": prev_chunk_id, "target": c_id, "type": "NEXT"})
            prev_chunk_id = c_id
            
        else:
            buffer.append(line_str)
            
    if buffer:
        p_id = current_dieu["chunk_id"] if current_dieu else (current_muc["chunk_id"] if current_muc else (current_chuong["chunk_id"] if current_chuong else doc_id))
        c_id = finalize_node("", "content", p_id)
        if prev_chunk_id and c_id:
            relationships.append({"source": prev_chunk_id, "target": c_id, "type": "NEXT"})

    # Assign next_id property directly on chunk dicts
    next_map = {r["source"]: r["target"] for r in relationships if r["type"] == "NEXT"}
    for c in chunks:
        c["next_id"] = next_map.get(c["chunk_id"], "None")

    return chunks, relationships

def print_visual_demo(doc_row: pd.Series, clean_text: str, chunks: List[Dict[str, Any]], relationships: List[Dict[str, Any]]):
    """
    Prints a clean, formatted ASCII visualization of the HTML cleaning & chunking process.
    """
    doc_id = str(doc_row.get("id", "DOC_01"))
    doc_title = str(doc_row.get("title", "Quy định Agribank"))
    raw_html = str(doc_row.get("content_html", ""))
    
    print("\n" + "=" * 90)
    print(f" DEMO PHÂN TÁCH MẪU: DOCUMENT [ID: {doc_id}]")
    print(f" Tiêu đề: {doc_title}")
    print("=" * 90)
    
    print("\n [1] SO SÁNH LÀM SẠCH HTML (BEFORE vs AFTER):")
    print(" 🔴 RAW HTML (TRƯỚC KHI LÀM SẠCH - 300 ký tự đầu):")
    print("    " + raw_html[:300].replace("\n", " ") + "...")
    print("\n 🟢 CLEAN TEXT & MARKDOWN TABLE (SAU KHI LÀM SẠCH - 300 ký tự đầu):")
    print("    " + clean_text[:300].replace("\n", " \n    ") + "...")

    print("\n [2] CẤU TRÚC PHÂN CẤP CÂY CÁC CHUNKS (HIERARCHY TREE):")
    print(f" 📄 Document: '{doc_title[:50]}...' (ID: {doc_id})")
    
    chuongs = [c for c in chunks if c["chunk_type"] == "chuong"]
    for chuong in chuongs:
        print(f" ├── 📁 [Chương] {chuong['header']} (ID: {chuong['chunk_id']})")
        mucs = [c for c in chunks if c["chunk_type"] == "muc" and c["parent_id"] == chuong["chunk_id"]]
        for muc in mucs:
            print(f" │   ├── 📂 [Mục] {muc['header']} (ID: {muc['chunk_id']})")
            dieus = [c for c in chunks if c["chunk_type"] == "dieu" and c["parent_id"] == muc["chunk_id"]]
            for dieu in dieus:
                print(f" │   │   └── 📄 [Điều] {dieu['header']} (ID: {dieu['chunk_id']})")
                print(f" │   │       ├── 🔗 [PART_OF] ➔ Document ({doc_id})")
                print(f" │   │       └── ➡️  [NEXT] ➔ Chunk ({dieu['next_id']})")
                
        # Direct dieus under chuong
        dieus_direct = [c for c in chunks if c["chunk_type"] == "dieu" and c["parent_id"] == chuong["chunk_id"]]
        for dieu in dieus_direct:
            print(f" │   ├── 📄 [Điều] {dieu['header']} (ID: {dieu['chunk_id']})")
            print(f" │   │   ├── 🔗 [PART_OF] ➔ Document ({doc_id})")
            print(f" │   │   └── ➡️  [NEXT] ➔ Chunk ({dieu['next_id']})")

    print("\n [3] THỐNG KÊ QUAN HỆ & CHUNKS:")
    part_of_count = sum(1 for r in relationships if r["type"] == "PART_OF")
    parent_of_count = sum(1 for r in relationships if r["type"] == "PARENT_OF")
    next_count = sum(1 for r in relationships if r["type"] == "NEXT")
    
    print(f"  • Tổng số Chunks: {len(chunks)}")
    print(f"  • Số quan hệ PART_OF (Chunk ➔ Document): {part_of_count}")
    print(f"  • Số quan hệ PARENT_OF (Cha ➔ Con): {parent_of_count}")
    print(f"  • Số quan hệ NEXT (Nối tiếp tuần tự): {next_count}")
    print("=" * 90 + "\n")

def process_all_documents():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    meta_path = os.path.join(base_dir, "metadata.csv")
    content_path = os.path.join(base_dir, "content.csv")
    
    if not os.path.exists(meta_path) or not os.path.exists(content_path):
        print(f"[!] Error: Missing metadata.csv or content.csv in {base_dir}")
        return

    meta_df = pd.read_csv(meta_path)
    content_df = pd.read_csv(content_path)
    merged_df = pd.merge(meta_df, content_df, on="id")
    
    print("\n" + "*" * 90)
    print(" THỰC THI BƯỚC 1: PHÂN TÍCH HTML, LÀM SẠCH VÀ PHÂN TÁCH CẤU TRÚC (CHUNKING)")
    print(f" Tổng số văn bản cần xử lý: {len(merged_df)}")
    print("*" * 90)
    
    all_chunks = []
    all_relationships = []
    summary_results = []
    
    for idx, row in merged_df.iterrows():
        doc_id = str(row["id"])
        doc_title = str(row["title"])
        raw_html = str(row["content_html"])
        
        clean_text = clean_html_content(raw_html)
        chunks, relationships = parse_hierarchical_chunks(doc_id, doc_title, clean_text)
        
        all_chunks.extend(chunks)
        all_relationships.extend(relationships)
        
        chuong_cnt = sum(1 for c in chunks if c["chunk_type"] == "chuong")
        muc_cnt = sum(1 for c in chunks if c["chunk_type"] == "muc")
        dieu_cnt = sum(1 for c in chunks if c["chunk_type"] == "dieu")
        
        summary_results.append({
            "doc_id": doc_id,
            "raw_html_len": len(raw_html),
            "clean_text_len": len(clean_text),
            "total_chunks": len(chunks),
            "chuong_count": chuong_cnt,
            "muc_count": muc_cnt,
            "dieu_count": dieu_cnt
        })
        
        # Print visual demo for sample output
        print_visual_demo(row, clean_text, chunks, relationships)
        
    # Save outputs
    out_chunks_path = os.path.join(base_dir, "chunks.json")
    out_rel_path = os.path.join(base_dir, "relationships.json")
    
    with open(out_chunks_path, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=2)
        
    with open(out_rel_path, "w", encoding="utf-8") as f:
        json.dump(all_relationships, f, ensure_ascii=False, indent=2)
        
    summary_df = pd.DataFrame(summary_results)
    
    print("\n" + "=" * 90)
    print(" TỔNG HỢP KẾT QUẢ PHÂN TÁCH VĂN BẢN (SUMMARY TABLE)")
    print("=" * 90)
    print(summary_df.to_string(index=False))
    print("-" * 90)
    print(" TỔNG CỘNG TOÀN BỘ BỘ DỮ LIỆU:")
    print(f"  • Tổng số Document gốc: {len(merged_df)}")
    print(f"  • Tổng số Chunks được tạo ra: {len(all_chunks)}")
    print(f"  • Tổng số Quan hệ được thiết lập: {len(all_relationships)}")
    print(f"    - PART_OF (liên kết về Document): {sum(1 for r in all_relationships if r['type'] == 'PART_OF')}")
    print(f"    - PARENT_OF (phân cấp Cha-Con): {sum(1 for r in all_relationships if r['type'] == 'PARENT_OF')}")
    print(f"    - NEXT (chuỗi đọc tuần tự): {sum(1 for r in all_relationships if r['type'] == 'NEXT')}")
    print("=" * 90 + "\n")

if __name__ == "__main__":
    process_all_documents()
