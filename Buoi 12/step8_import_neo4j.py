import os
import sys
import pandas as pd
from dotenv import load_dotenv
from neo4j import GraphDatabase

# Reconfigure stdout for UTF-8 in Windows terminal
sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

# Constraints Cypher queries
CONSTRAINTS_CYPHER = [
    "CREATE CONSTRAINT doc_so_ky_hieu_uniq IF NOT EXISTS FOR (d:Document) REQUIRE d.so_ky_hieu IS UNIQUE;",
    "CREATE CONSTRAINT coquan_name_uniq IF NOT EXISTS FOR (c:CoQuan) REQUIRE c.name IS UNIQUE;",
    "CREATE CONSTRAINT nguoiky_name_uniq IF NOT EXISTS FOR (n:NguoiKy) REQUIRE n.name IS UNIQUE;",
    "CREATE CONSTRAINT doituong_name_uniq IF NOT EXISTS FOR (d:DoiTuongApDung) REQUIRE d.name IS UNIQUE;",
    "CREATE CONSTRAINT linhvuc_name_uniq IF NOT EXISTS FOR (l:LinhVuc) REQUIRE l.name IS UNIQUE;"
]

# Query for Node & Relationship Counts
COUNT_NODES_CYPHER = """
MATCH (n)
RETURN labels(n)[0] AS label, count(*) AS count
ORDER BY count DESC;
"""

COUNT_RELS_CYPHER = """
MATCH ()-[r]->()
RETURN type(r) AS rel_type, count(*) AS count
ORDER BY count DESC;
"""

def create_constraints(session):
    print("  -> Tạo Uniqueness Constraints cho các Node labels...")
    for cypher in CONSTRAINTS_CYPHER:
        try:
            session.run(cypher)
        except Exception as e:
            print(f"     [WARNING] Constraint error: {e}")

def get_graph_stats(session):
    node_counts = {}
    rel_counts = {}
    
    res_nodes = session.run(COUNT_NODES_CYPHER)
    for rec in res_nodes:
        label = rec["label"]
        if label:
            node_counts[label] = rec["count"]

    res_rels = session.run(COUNT_RELS_CYPHER)
    for rec in res_rels:
        rtype = rec["rel_type"]
        if rtype:
            rel_counts[rtype] = rec["count"]

    return node_counts, rel_counts

def run_import_pipeline(driver, database, df_docs, df_entities, df_rels, run_number=1):
    print(f"\n--- [THỰC THI IMPORT LẦN {run_number}] ---")
    import_errors = []

    with driver.session(database=database) as session:
        # 1. Create Constraints
        create_constraints(session)

        # 2. Import Document Nodes
        print(f"  -> Merging {len(df_docs)} Document nodes...")
        doc_merge_cypher = """
        UNWIND $batch AS row
        MERGE (d:Document {so_ky_hieu: row.so_ky_hieu})
        ON CREATE SET
          d.doc_id = row.doc_id,
          d.title = row.title,
          d.loai_van_ban = row.loai_van_ban,
          d.ngay_ban_hanh = row.ngay_ban_hanh,
          d.ngay_co_hieu_luc = row.ngay_co_hieu_luc,
          d.tinh_trang_hieu_luc = row.tinh_trang_hieu_luc
        ON MATCH SET
          d.doc_id = row.doc_id,
          d.title = row.title,
          d.loai_van_ban = row.loai_van_ban,
          d.ngay_ban_hanh = row.ngay_ban_hanh,
          d.ngay_co_hieu_luc = row.ngay_co_hieu_luc,
          d.tinh_trang_hieu_luc = row.tinh_trang_hieu_luc;
        """
        doc_batch = []
        for _, row in df_docs.iterrows():
            doc_batch.append({
                'so_ky_hieu': str(row.get('so_ky_hieu', '')).strip(),
                'doc_id': str(row.get('id', '')).strip(),
                'title': str(row.get('title', '')).strip() if pd.notna(row.get('title')) else "",
                'loai_van_ban': str(row.get('loai_van_ban', '')).strip() if pd.notna(row.get('loai_van_ban')) else "",
                'ngay_ban_hanh': str(row.get('ngay_ban_hanh', '')).strip() if pd.notna(row.get('ngay_ban_hanh')) else "",
                'ngay_co_hieu_luc': str(row.get('ngay_co_hieu_luc', '')).strip() if pd.notna(row.get('ngay_co_hieu_luc')) else "",
                'tinh_trang_hieu_luc': str(row.get('tinh_trang_hieu_luc', '')).strip() if pd.notna(row.get('tinh_trang_hieu_luc')) else ""
            })
        session.run(doc_merge_cypher, batch=doc_batch)

        # 3. Import Entity Nodes by type
        print(f"  -> Merging {len(df_entities)} Entity nodes...")
        entity_cypher_template = """
        UNWIND $batch AS row
        MERGE (e:{label} {{name: row.name}});
        """
        by_etype = df_entities.groupby('entity_type')
        for etype, group in by_etype:
            if etype in ["CoQuan", "NguoiKy", "DoiTuongApDung", "LinhVuc"]:
                batch = [{'name': str(n).strip()} for n in group['canonical_name'].unique() if str(n).strip()]
                cypher = entity_cypher_template.format(label=etype)
                session.run(cypher, batch=batch)

        # 4. Import Relationships by type using UNWIND batches
        print(f"  -> Merging {len(df_rels)} Relationships bằng UNWIND batches...")

        batch_queries = {
            "BAN_HANH_BOI": """
                UNWIND $batch AS row
                MATCH (d:Document {so_ky_hieu: row.source}), (e:CoQuan {name: row.target})
                MERGE (d)-[r:BAN_HANH_BOI]->(e)
                ON CREATE SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence
                ON MATCH SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence;
            """,
            "KY_BOI": """
                UNWIND $batch AS row
                MATCH (d:Document {so_ky_hieu: row.source}), (e:NguoiKy {name: row.target})
                MERGE (d)-[r:KY_BOI]->(e)
                ON CREATE SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence
                ON MATCH SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence;
            """,
            "AP_DUNG_CHO": """
                UNWIND $batch AS row
                MATCH (d:Document {so_ky_hieu: row.source}), (e:DoiTuongApDung {name: row.target})
                MERGE (d)-[r:AP_DUNG_CHO]->(e)
                ON CREATE SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence
                ON MATCH SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence;
            """,
            "THUOC_LINH_VUC": """
                UNWIND $batch AS row
                MATCH (d:Document {so_ky_hieu: row.source}), (e:LinhVuc {name: row.target})
                MERGE (d)-[r:THUOC_LINH_VUC]->(e)
                ON CREATE SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence
                ON MATCH SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence;
            """,
            "THAM_CHIEU": """
                UNWIND $batch AS row
                MATCH (d1:Document {so_ky_hieu: row.source}), (d2:Document {so_ky_hieu: row.target})
                MERGE (d1)-[r:THAM_CHIEU]->(d2)
                ON CREATE SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence
                ON MATCH SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence;
            """,
            "SUA_DOI_BO_SUNG": """
                UNWIND $batch AS row
                MATCH (d1:Document {so_ky_hieu: row.source}), (d2:Document {so_ky_hieu: row.target})
                MERGE (d1)-[r:SUA_DOI_BO_SUNG]->(d2)
                ON CREATE SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence
                ON MATCH SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence;
            """,
            "THAY_THE_BOI": """
                UNWIND $batch AS row
                MATCH (d1:Document {so_ky_hieu: row.source}), (d2:Document {so_ky_hieu: row.target})
                MERGE (d1)-[r:THAY_THE_BOI]->(d2)
                ON CREATE SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence
                ON MATCH SET r.method=row.method, r.confidence=row.confidence, r.evidence=row.evidence;
            """
        }

        by_rtype = df_rels.groupby('relationship_type')
        for rtype, group in by_rtype:
            if rtype in batch_queries:
                batch = []
                for _, r in group.iterrows():
                    batch.append({
                        'source': str(r['source']).strip(),
                        'target': str(r['target']).strip(),
                        'method': str(r.get('method', '')).strip(),
                        'confidence': float(r.get('confidence', 1.0)),
                        'evidence': str(r.get('evidence', '')).strip()
                    })
                cypher = batch_queries[rtype]
                session.run(cypher, batch=batch)

        # Get Stats after import
        node_stats, rel_stats = get_graph_stats(session)

    return node_stats, rel_stats, import_errors

def main():
    print("=" * 60)
    print("BƯỚC 8: IMPORT KNOWLEDGE GRAPH VÀO NEO4J (IDEMPOTENT CHECK)")
    print("=" * 60)

    # 1. Read config from .env
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", os.getenv("NEO4J_USERNAME", "neo4j"))
    password = os.getenv("NEO4J_PASSWORD")
    database = os.getenv("NEO4J_DATABASE", os.getenv("NEO4J_DB", "neo4j"))

    if not password:
        print("[ERROR] Thiếu NEO4J_PASSWORD trong .env!")
        sys.exit(1)

    # 2. Check input CSV files
    doc_csv = "cleaned_documents.csv"
    entity_csv = "entities.csv"
    rel_csv = "relationships.csv"

    for p in [doc_csv, entity_csv, rel_csv]:
        if not os.path.exists(p):
            print(f"[ERROR] Không tìm thấy file: {p}")
            sys.exit(1)

    df_docs = pd.read_csv(doc_csv)
    df_entities = pd.read_csv(entity_csv)
    df_rels = pd.read_csv(rel_csv)

    print(f"\n[1] Dữ liệu chuẩn bị import:")
    print(f"  - Document Nodes:     {len(df_docs)} dòng")
    print(f"  - Entity Nodes:       {df_entities['canonical_name'].nunique()} thực thể duy nhất")
    print(f"  - Valid Relationships: {len(df_rels)} dòng")

    driver = GraphDatabase.driver(uri, auth=(user, password))

    try:
        # Run 1
        nodes_run1, rels_run1, errors_run1 = run_import_pipeline(
            driver, database, df_docs, df_entities, df_rels, run_number=1
        )

        # Run 2 (Idempotency test)
        nodes_run2, rels_run2, errors_run2 = run_import_pipeline(
            driver, database, df_docs, df_entities, df_rels, run_number=2
        )

        # 3. Report & Compare Run 1 vs Run 2
        print("\n" + "=" * 60)
        print("BÁO CÁO KẾT QUẢ IMPORT VÀ KIỂM TRA IDEMPOTENCY (LẦN 1 VS LẦN 2):")
        print("=" * 60)

        print("\n  [A] Thống kê số Node theo Label:")
        print(f"    {'Label Node':<20} | {'Lần 1':<10} | {'Lần 2':<10} | {'Chênh lệch':<10}")
        print("    " + "-" * 55)
        all_labels = sorted(set(nodes_run1.keys()).union(set(nodes_run2.keys())))
        total_nodes_r1 = sum(nodes_run1.values())
        total_nodes_r2 = sum(nodes_run2.values())

        for label in all_labels:
            c1 = nodes_run1.get(label, 0)
            c2 = nodes_run2.get(label, 0)
            diff = c2 - c1
            print(f"    {label:<20} | {c1:<10} | {c2:<10} | {diff:<10}")

        print(f"    {'TỔNG NODE':<20} | {total_nodes_r1:<10} | {total_nodes_r2:<10} | {total_nodes_r2 - total_nodes_r1:<10}")

        print("\n  [B] Thống kê số Relationship theo Type:")
        print(f"    {'Relationship Type':<20} | {'Lần 1':<10} | {'Lần 2':<10} | {'Chênh lệch':<10}")
        print("    " + "-" * 55)
        all_rtypes = sorted(set(rels_run1.keys()).union(set(rels_run2.keys())))
        total_rels_r1 = sum(rels_run1.values())
        total_rels_r2 = sum(rels_run2.values())

        for rtype in all_rtypes:
            c1 = rels_run1.get(rtype, 0)
            c2 = rels_run2.get(rtype, 0)
            diff = c2 - c1
            print(f"    {rtype:<20} | {c1:<10} | {c2:<10} | {diff:<10}")

        print(f"    {'TỔNG RELATIONSHIP':<20} | {total_rels_r1:<10} | {total_rels_r2:<10} | {total_rels_r2 - total_rels_r1:<10}")

        print(f"\n  [C] Số lỗi import:")
        print(f"    + Lỗi Lần 1: {len(errors_run1)}")
        print(f"    + Lỗi Lần 2: {len(errors_run2)}")

        # Check PASS criteria
        node_diff = total_nodes_r2 - total_nodes_r1
        rel_diff = total_rels_r2 - total_rels_r1

        is_idempotent = (node_diff == 0 and rel_diff == 0)
        has_nodes_and_rels = (total_nodes_r2 > 0 and total_rels_r2 > 0)

        if is_idempotent and has_nodes_and_rels and len(errors_run2) == 0:
            print("\n" + "=" * 60)
            print("KẾT QUẢ BƯỚC 8: [PASS]")
            print("Import Idempotency kiểm tra thành công! Lần 2 KHÔNG tạo duplicate node/edge.")
            print("=" * 60)
        elif is_idempotent and has_nodes_and_rels:
            print("\n" + "=" * 60)
            print("KẾT QUẢ BƯỚC 8: [PASS]")
            print(f"Import thành công! Lần 2 không tạo duplicate (chênh lệch Node={node_diff}, Rel={rel_diff}). Số lỗi={len(errors_run2)}.")
            print("=" * 60)
        else:
            print("\n" + "=" * 60)
            print("KẾT QUẢ BƯỚC 8: [FAIL]")
            print(f"Phát hiện chênh lệch giữa Lần 1 và Lần 2! (Node diff={node_diff}, Rel diff={rel_diff})")
            print("=" * 60)

    finally:
        driver.close()
        print("  [INFO] Đã đóng Neo4j driver an toàn.")

if __name__ == "__main__":
    main()
