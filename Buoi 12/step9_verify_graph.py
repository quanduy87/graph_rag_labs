import os
import sys
import pandas as pd
from dotenv import load_dotenv
from neo4j import GraphDatabase

# Reconfigure stdout for UTF-8 in Windows terminal
sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

def main():
    print("=" * 60)
    print("BƯỚC 9: KIỂM TRA VÀ TRỰC QUAN HÓA KNOWLEDGE GRAPH TRÊN NEO4J")
    print("=" * 60)

    # 1. Read config from .env
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", os.getenv("NEO4J_USERNAME", "neo4j"))
    password = os.getenv("NEO4J_PASSWORD")
    database = os.getenv("NEO4J_DATABASE", os.getenv("NEO4J_DB", "neo4j"))

    if not password:
        print("[ERROR] Thiếu NEO4J_PASSWORD trong file .env!")
        sys.exit(1)

    # 2. Read CSV Input Files for Comparison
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

    csv_doc_count = df_docs['so_ky_hieu'].nunique()
    csv_entity_by_type = df_entities.groupby('entity_type')['canonical_name'].nunique().to_dict()
    csv_total_entities = df_entities['canonical_name'].nunique()
    csv_rels_by_type = df_rels['relationship_type'].value_counts().to_dict()
    csv_total_rels = len(df_rels)

    print(f"\n[1] Thống kê dữ liệu từ các file CSV trước Import:")
    print(f"  - Document CSV:       {csv_doc_count} so_ky_hieu")
    print(f"  - Entities CSV:       {csv_total_entities} canonical entities duy nhất ({csv_entity_by_type})")
    print(f"  - Relationships CSV:  {csv_total_rels} quan hệ ({csv_rels_by_type})")

    # 3. Connect to Neo4j and Run Verification Queries
    driver = GraphDatabase.driver(uri, auth=(user, password))

    try:
        with driver.session(database=database) as session:
            print(f"\n[2] Đã kết nối Neo4j database '{database}'. Đang chạy các query trực quan hóa & kiểm tra...")

            # Query 9.1: Node count by Label
            print("\n  ============================================================")
            print("  9.1. QUERY: THỐNG KÊ SỐ NODE THEO LABEL IN NEO4J")
            print("  ============================================================")
            q1 = """
            MATCH (n)
            RETURN labels(n)[0] AS label, count(*) AS total
            ORDER BY total DESC;
            """
            neo4j_nodes = {}
            res1 = session.run(q1)
            print(f"  {'Node Label':<20} | {'Neo4j Count':<12} | {'CSV Count':<12} | {'Trạng thái':<10}")
            print("  " + "-" * 60)
            for rec in res1:
                lbl = rec['label']
                cnt = rec['total']
                neo4j_nodes[lbl] = cnt

            # Map CSV expected counts
            expected_nodes = {
                'Document': csv_doc_count,
                'CoQuan': csv_entity_by_type.get('CoQuan', 0),
                'NguoiKy': csv_entity_by_type.get('NguoiKy', 0),
                'DoiTuongApDung': csv_entity_by_type.get('DoiTuongApDung', 0),
                'LinhVuc': csv_entity_by_type.get('LinhVuc', 0)
            }

            all_labels = sorted(set(neo4j_nodes.keys()).union(set(expected_nodes.keys())))
            nodes_match = True
            for lbl in all_labels:
                nc = neo4j_nodes.get(lbl, 0)
                ec = expected_nodes.get(lbl, 0)
                status = "MATCH" if nc == ec else "MISMATCH"
                if nc != ec:
                    nodes_match = False
                print(f"  {lbl:<20} | {nc:<12} | {ec:<12} | {status:<10}")

            neo4j_total_nodes = sum(neo4j_nodes.values())
            expected_total_nodes = sum(expected_nodes.values())
            print(f"  {'TỔNG NODE':<20} | {neo4j_total_nodes:<12} | {expected_total_nodes:<12} | {'MATCH' if neo4j_total_nodes == expected_total_nodes else 'MISMATCH':<10}")

            # Query 9.2: Relationship count by Type
            print("\n  ============================================================")
            print("  9.2. QUERY: THỐNG KÊ SỐ RELATIONSHIP THEO TYPE IN NEO4J")
            print("  ============================================================")
            q2 = """
            MATCH ()-[r]->()
            RETURN type(r) AS relationship_type, count(*) AS total
            ORDER BY total DESC;
            """
            neo4j_rels = {}
            res2 = session.run(q2)
            print(f"  {'Relationship Type':<20} | {'Neo4j Count':<12} | {'CSV Count':<12} | {'Trạng thái':<10}")
            print("  " + "-" * 60)
            for rec in res2:
                rtype = rec['relationship_type']
                cnt = rec['total']
                neo4j_rels[rtype] = cnt

            all_rtypes = sorted(set(neo4j_rels.keys()).union(set(csv_rels_by_type.keys())))
            rels_match = True
            for rtype in all_rtypes:
                nc = neo4j_rels.get(rtype, 0)
                ec = csv_rels_by_type.get(rtype, 0)
                status = "MATCH" if nc == ec else "MISMATCH"
                if nc != ec:
                    rels_match = False
                print(f"  {rtype:<20} | {nc:<12} | {ec:<12} | {status:<10}")

            neo4j_total_rels = sum(neo4j_rels.values())
            print(f"  {'TỔNG RELATIONSHIP':<20} | {neo4j_total_rels:<12} | {csv_total_rels:<12} | {'MATCH' if neo4j_total_rels == csv_total_rels else 'MISMATCH':<10}")

            # Query 9.4: Document -> NguoiKy sample
            print("\n  ============================================================")
            print("  9.4. QUERY SAMPLE: DOCUMENT -[:KY_BOI]-> NGUOIKY")
            print("  ============================================================")
            q4 = """
            MATCH (d:Document)-[r:KY_BOI]->(p:NguoiKy)
            RETURN d.so_ky_hieu AS doc, p.name AS signer, r.evidence AS evidence
            LIMIT 5;
            """
            res4 = session.run(q4)
            for i, rec in enumerate(res4, 1):
                print(f"  [{i}] ({rec['doc']}) -[:KY_BOI]-> ({rec['signer']})")
                print(f"       Evidence: {repr(rec['evidence'][:90])}...")

            # Query 9.5: Document -> DoiTuongApDung sample
            print("\n  ============================================================")
            print("  9.5. QUERY SAMPLE: DOCUMENT -[:AP_DUNG_CHO]-> DOITUONGAPDUNG")
            print("  ============================================================")
            q5 = """
            MATCH (d:Document)-[r:AP_DUNG_CHO]->(o:DoiTuongApDung)
            RETURN d.so_ky_hieu AS doc, o.name AS target, r.evidence AS evidence
            LIMIT 5;
            """
            res5 = session.run(q5)
            for i, rec in enumerate(res5, 1):
                print(f"  [{i}] ({rec['doc']}) -[:AP_DUNG_CHO]-> ({rec['target']})")
                print(f"       Evidence: {repr(rec['evidence'][:90])}...")

            # Query 9.6: Document -> Document relations sample
            print("\n  ============================================================")
            print("  9.6. QUERY SAMPLE: DOCUMENT -> DOCUMENT RELATIONS")
            print("  ============================================================")
            q6 = """
            MATCH (a:Document)-[r:THAM_CHIEU|SUA_DOI_BO_SUNG|THAY_THE_BOI]->(b:Document)
            RETURN a.so_ky_hieu AS doc_a, type(r) AS rel_type, b.so_ky_hieu AS doc_b, r.evidence AS evidence
            LIMIT 5;
            """
            res6 = session.run(q6)
            for i, rec in enumerate(res6, 1):
                print(f"  [{i}] ({rec['doc_a']}) -[:{rec['rel_type']}]-> ({rec['doc_b']})")
                print(f"       Evidence: {repr(rec['evidence'][:90])}...")

            # Query 9.7: Reference Chain Sample
            print("\n  ============================================================")
            print("  9.7. QUERY SAMPLE: CHUỖI THAM CHIẾU (DOCUMENT -> DOCUMENT -> DOCUMENT)")
            print("  ============================================================")
            q7 = """
            MATCH path=(d1:Document)-[:THAM_CHIEU|SUA_DOI_BO_SUNG*1..3]->(d2:Document)
            WHERE length(path) > 1
            RETURN [n in nodes(path) | n.so_ky_hieu] AS doc_chain, [r in relationships(path) | type(r)] AS rel_chain
            LIMIT 3;
            """
            res7 = session.run(q7)
            records7 = list(res7)
            if records7:
                for i, rec in enumerate(records7, 1):
                    chain_str = " -> ".join([f"{doc} ({rel})" if idx < len(rec['rel_chain']) else doc for idx, (doc, rel) in enumerate(zip(rec['doc_chain'], rec['rel_chain'] + ['']))])
                    print(f"  [{i}] {chain_str}")
            else:
                print("  (Không có chuỗi tham chiếu dài > 1 giữa các văn bản trong 30 doc corpus)")

            # Final PASS/FAIL verdict
            print("\n" + "=" * 60)
            print("KẾT QUẢ ĐỐI CHIẾU DỮ LIỆU:")
            print("=" * 60)
            print(f"  - Node Match (Neo4j vs CSV):         {'PASS' if nodes_match else 'FAIL'}")
            print(f"  - Relationship Match (Neo4j vs CSV): {'PASS' if rels_match else 'FAIL'}")

            if nodes_match and rels_match:
                print("\n" + "=" * 60)
                print("KẾT QUẢ BƯỚC 9: [PASS]")
                print("Knowledge Graph hoàn toàn chính xác và đối chiếu 100% với CSV.")
                print("=" * 60)
            else:
                print("\n" + "=" * 60)
                print("KẾT QUẢ BƯỚC 9: [FAIL]")
                print("Phát hiện chênh lệch bất thường giữa Neo4j và CSV.")
                print("=" * 60)

    finally:
        driver.close()
        print("  [INFO] Đã đóng Neo4j driver an toàn.")

if __name__ == "__main__":
    main()
