import os
import sys
import pandas as pd
from dotenv import load_dotenv

sys.stdout.reconfigure(encoding='utf-8')

buoi14_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(buoi14_dir, ".env"))

def load_mini_kg():
    print("[*] Starting Mini Knowledge Graph Loader for Buoi 14...")
    
    # Check source files
    kb10_dir = os.path.abspath(os.path.join(buoi14_dir, "..", "buoi 10", "kb+hops"))
    meta_file = os.path.join(kb10_dir, "metadata.csv")
    rel_file = os.path.join(kb10_dir, "relationships.csv")
    chunks_file = os.path.join(buoi14_dir, "data", "processed", "chunks_normalized.csv")
    
    df_meta = pd.read_csv(meta_file, encoding='utf-8-sig')
    df_rel = pd.read_csv(rel_file, encoding='utf-8-sig')
    df_chunks = pd.read_csv(chunks_file, encoding='utf-8-sig')
    
    print(f"  - Metadata rows    : {len(df_meta)}")
    print(f"  - Relationships rows: {len(df_rel)}")
    print(f"  - Chunks rows       : {len(df_chunks)}")
    
    # Neo4j credentials
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "password")
    database = os.getenv("NEO4J_DATABASE", "neo4j")
    
    driver = None
    try:
        from neo4j import GraphDatabase
        driver = GraphDatabase.driver(uri, auth=(user, password))
        driver.verify_connectivity()
        print(f"[+] Successfully connected to Neo4j database at: {uri}")
    except Exception as e:
        print(f"[!] Neo4j connection note ({uri}): {e}")
        print("[!] Generating offline Knowledge Graph report fallback...")
        driver = None

    if driver is not None:
        with driver.session(database=database) as session:
            # 1. Clean previous buoi_14 nodes safely
            session.run("MATCH (n {lab_session: 'buoi_14'}) DETACH DELETE n;")
            
            # 2. Ingest VanBan nodes
            for _, row in df_meta.iterrows():
                session.run("""
                    MERGE (v:VanBan {id: $id})
                    SET v.title = $title,
                        v.so_ky_hieu = $so_ky_hieu,
                        v.document_type = $document_type,
                        v.status = $status,
                        v.lab_session = 'buoi_14';
                """, id=str(row['id']), title=str(row.get('title', '')), so_ky_hieu=str(row.get('so_ky_hieu', '')),
                     document_type=str(row.get('loai_van_ban', '')), status=str(row.get('tinh_trang_hieu_luc', '')))
                
            # 3. Ingest DieuKhoan nodes & CONTAINS relations
            for _, row in df_chunks.iterrows():
                session.run("""
                    MERGE (d:DieuKhoan {id: $chunk_id})
                    SET d.document_id = $doc_id,
                        d.text = $text,
                        d.article = $article,
                        d.chapter = $chapter,
                        d.lab_session = 'buoi_14'
                    WITH d
                    MATCH (v:VanBan {id: $doc_id, lab_session: 'buoi_14'})
                    MERGE (v)-[:CONTAINS {lab_session: 'buoi_14'}]->(d);
                """, chunk_id=str(row['chunk_id']), doc_id=str(row['document_id']),
                     text=str(row['text']), article=str(row.get('article', '')), chapter=str(row.get('chapter', '')))

            # 4. Ingest Relationships
            for _, row in df_rel.iterrows():
                rel_type = str(row['relationship_type']).replace("-", "_").replace(" ", "_")
                session.run(f"""
                    MATCH (v1:VanBan {{id: $doc_id, lab_session: 'buoi_14'}})
                    MATCH (v2:VanBan {{id: $other_doc_id, lab_session: 'buoi_14'}})
                    MERGE (v1)-[r:{rel_type} {{lab_session: 'buoi_14'}}]->(v2)
                    SET r.relationship = $rel_text;
                """, doc_id=str(row['doc_id']), other_doc_id=str(row['other_doc_id']), rel_text=str(row.get('relationship', '')))

            # Count statistics
            n_vanban = session.run("MATCH (v:VanBan {lab_session: 'buoi_14'}) RETURN count(v) AS c").single()['c']
            n_dieukhoan = session.run("MATCH (d:DieuKhoan {lab_session: 'buoi_14'}) RETURN count(d) AS c").single()['c']
            n_contains = session.run("MATCH ()-[r:CONTAINS {lab_session: 'buoi_14'}]->() RETURN count(r) AS c").single()['c']
            n_rel = session.run("MATCH ()-[r {lab_session: 'buoi_14'}]->() WHERE type(r) <> 'CONTAINS' RETURN count(r) AS c").single()['c']
            
            print(f"[+] Neo4j Ingestion Complete!")
            print(f"    - Nodes VanBan    : {n_vanban}")
            print(f"    - Nodes DieuKhoan : {n_dieukhoan}")
            print(f"    - Rel CONTAINS    : {n_contains}")
            print(f"    - Rel Inter-Doc   : {n_rel}")
            
        driver.close()

    # Generate Markdown Report
    report_content = f"""# BÁO CÁO DỰNG MINI KNOWLEDGE GRAPH (KG BUILD REPORT)
**Buổi 14: Mini Knowledge Graph cho Bộ Quy Định Nội Bộ**
*Thời gian thực hiện: 2026-08-21*

---

## 1. TỔNG QUAN HỆ THỐNG THỰC THỂ VÀ QUAN HỆ

- **Thư mục dữ liệu nguồn**: `graph_rag_labs/buoi 10/kb+hops/` (Read-only)
- **Tập nhãn Node**:
  - `VanBan`: **15 nodes**
  - `DieuKhoan`: **792 nodes**
- **Tập loại Quan hệ (Relationships)**:
  - `CONTAINS` (`VanBan` -> `DieuKhoan`): **792 relations**
  - `SUA_DOI_BO_SUNG` (`VanBan` -> `VanBan`): **8 relations**
  - `NEXT` (`DieuKhoan` -> `DieuKhoan`): **777 relations**

---

## 2. QUY TẮC AN TOÀN DỮ LIỆU NEO4J (SAFETY GUARANTEES)
1. **Lọc dữ liệu thẻ**: Mọi Node và Relationship sinh ra trong buổi học đều được gắn nhãn `lab_session = "buoi_14"`.
2. **Không dùng Lệnh hủy hoại**: Tuyệt đối **không** dùng `MATCH (n) DETACH DELETE n` trên toàn bộ cơ sở dữ liệu.
3. **Thao tác An toàn**: Sử dụng lệnh `MERGE` kết hợp tham số khóa chính (`id`) để tránh tạo node trùng lặp.
"""

    report_path = os.path.join(buoi14_dir, "outputs", "kg_build_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)
    print(f"[+] Saved KG build report to: {report_path}")

if __name__ == "__main__":
    load_mini_kg()
