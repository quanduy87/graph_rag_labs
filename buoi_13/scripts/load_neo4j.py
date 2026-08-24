import os
import sys
import pandas as pd

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Try importing dotenv
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

def load_to_neo4j():
    # Attempt to import neo4j driver
    try:
        from neo4j import GraphDatabase
    except ImportError:
        print("=" * 60)
        print(" THÔNG BÁO: Chưa cài đặt thư viện 'neo4j'")
        print(" Để chạy nạp dữ liệu vào Neo4j, hãy thực hiện:")
        print("   pip install neo4j python-dotenv")
        print("=" * 60)
        return

    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    password = os.getenv("NEO4J_PASSWORD", "password")
    database = os.getenv("NEO4J_DATABASE", "neo4j")

    print("=" * 60)
    print(" NẠP DỮ LIỆU WIKI RISK GRAPH VÀO NEO4J")
    print("=" * 60)
    print(f"Connecting to Neo4j at {uri} (Database: {database})...")

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "outputs")
    entities_path = os.path.join(output_dir, "entities.csv")
    relations_path = os.path.join(output_dir, "relations.csv")

    if not os.path.exists(entities_path) or not os.path.exists(relations_path):
        print("LỖI: Chưa có outputs/entities.csv hoặc outputs/relations.csv. Hãy chạy scripts/build_entities.py trước.")
        return

    entities_df = pd.read_csv(entities_path).fillna('')
    relations_df = pd.read_csv(relations_path).fillna('')

    try:
        driver = GraphDatabase.driver(uri, auth=(user, password))
        driver.verify_connectivity()
    except Exception as e:
        print("\n❌ KHÔNG THỂ KẾT NỐI ĐẾN NEO4J INSTANCE:")
        print(f"   Lỗi: {e}")
        print("\nHƯỚNG DẪN XỬ LÝ:")
        print("1. Đảm bảo Neo4j Desktop hoặc Neo4j Docker container đang chạy.")
        print("2. Tạo file `.env` tại thư mục gốc với các thông số:")
        print("   NEO4J_URI=bolt://localhost:7687")
        print("   NEO4J_USER=neo4j")
        print("   NEO4J_PASSWORD=your_password")
        print("   NEO4J_DATABASE=neo4j")
        print("3. Các file Markdown Wiki và CSV đã được tạo hoàn chỉnh ở các bước trước.")
        return

    with driver.session(database=database) as session:
        # Create Constraints
        schema_path = os.path.join(base_dir, "cypher", "schema.cypher")
        if os.path.exists(schema_path):
            with open(schema_path, "r", encoding="utf-8") as f:
                schema_cypher = f.read()
            for stmt in schema_cypher.split(";"):
                stmt = stmt.strip()
                if stmt and not stmt.startswith("//"):
                    session.run(stmt)
            print(" Đã áp dụng Constraint & Index từ cypher/schema.cypher")

        # Load Entities
        node_counts = {"RuiRo": 0, "KiemSoat": 0, "SuKienRuiRo": 0}
        for _, row in entities_df.iterrows():
            etype = row['type']
            props = row.to_dict()
            
            if etype == "RuiRo":
                query = """
                MERGE (r:RuiRo {id: $id})
                SET r += $props
                """
            elif etype == "KiemSoat":
                query = """
                MERGE (k:KiemSoat {id: $id})
                SET k += $props
                """
            elif etype == "SuKienRuiRo":
                query = """
                MERGE (s:SuKienRuiRo {id: $id})
                SET s += $props
                """
            else:
                continue

            session.run(query, id=row['id'], props=props)
            node_counts[etype] = node_counts.get(etype, 0) + 1

        print(f" Đã MERGE {node_counts['RuiRo']} node RuiRo, {node_counts['KiemSoat']} node KiemSoat, {node_counts['SuKienRuiRo']} node SuKienRuiRo")

        # Load Relations
        edge_count = 0
        for _, row in relations_df.iterrows():
            rel_type = row['relationship_type']
            rel_props = row.to_dict()

            if rel_type == "MITIGATES":
                query = """
                MATCH (k:KiemSoat {id: $source_id})
                MATCH (r:RuiRo {id: $target_id})
                MERGE (k)-[rel:MITIGATES]->(r)
                SET rel += $rel_props
                """
            elif rel_type == "OBSERVED_AS":
                query = """
                MATCH (r:RuiRo {id: $source_id})
                MATCH (s:SuKienRuiRo {id: $target_id})
                MERGE (r)-[rel:OBSERVED_AS]->(s)
                SET rel += $rel_props
                """
            else:
                continue

            session.run(query, source_id=row['source_id'], target_id=row['target_id'], rel_props=rel_props)
            edge_count += 1

        print(f" Đã MERGE {edge_count} relationships ({relations_df['relationship_type'].value_counts().to_dict()})")

    driver.close()
    print("\n NẠP DỮ LIỆU VÀO NEO4J HOÀN TẤT THÀNH CÔNG!")

if __name__ == "__main__":
    load_to_neo4j()
