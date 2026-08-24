import os
import sys
import pandas as pd
from dotenv import load_dotenv

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(BASE_DIR, "src"))

# Load environment
load_dotenv(os.path.join(BASE_DIR, ".env"))

def main():
    print("[*] Starting Secure Knowledge Graph Loader (Buoi 15)...")
    sec_csv = os.path.join(BASE_DIR, "data", "processed", "chunks_secure.csv")
    if not os.path.exists(sec_csv):
        print(f"[!] Error: Secure dataset file not found at {sec_csv}")
        return

    df = pd.read_csv(sec_csv, encoding="utf-8-sig")
    print(f"[+] Loaded {len(df)} secure chunks.")

    # Neo4j credentials
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USERNAME") or os.getenv("NEO4J_USER") or "neo4j"
    password = os.getenv("NEO4J_PASSWORD", "abcd1234")
    database = os.getenv("NEO4J_DATABASE", "neo4j")

    driver = None
    try:
        from neo4j import GraphDatabase
        driver = GraphDatabase.driver(uri, auth=(user, password))
        driver.verify_connectivity()
        print(f"[+] Successfully connected to Neo4j at {uri} (User: {user})")
    except Exception as e:
        print(f"[!] Neo4j connection notice ({uri}): {e}")
        print("[!] Generating fallback offline simulation mode...")
        driver = None

    if driver is not None:
        with driver.session(database=database) as session:
            # 1. Update DieuKhoan nodes with allowed_roles list
            print("[*] Updating DieuKhoan nodes with allowed_roles property...")
            dieukhoan_count = 0
            doc_roles_map = {}

            for _, row in df.iterrows():
                chunk_id = str(row["chunk_id"])
                doc_id = str(row["document_id"])
                roles_str = str(row["allowed_roles"])
                roles_list = [r.strip() for r in roles_str.split(",") if r.strip()]

                # Track document-level roles (union of chunk roles)
                if doc_id not in doc_roles_map:
                    doc_roles_map[doc_id] = set()
                doc_roles_map[doc_id].update(roles_list)

                session.run("""
                    MERGE (d:DieuKhoan {id: $chunk_id})
                    SET d.allowed_roles = $roles_list,
                        d.security_group = $sec_group,
                        d.lab_session = 'buoi_15'
                """, chunk_id=chunk_id, roles_list=roles_list, sec_group=str(row.get("security_group", "")))
                dieukhoan_count += 1

            # 2. Update VanBan nodes with allowed_roles list
            print("[*] Updating VanBan nodes with allowed_roles property...")
            vanban_count = 0
            for doc_id, roles_set in doc_roles_map.items():
                roles_list = sorted(list(roles_set))
                session.run("""
                    MERGE (v:VanBan {id: $doc_id})
                    SET v.allowed_roles = $roles_list,
                        v.lab_session = 'buoi_15'
                """, doc_id=doc_id, roles_list=roles_list)
                vanban_count += 1

            # 3. Verification Cypher Queries
            print("\n--- NEO4J RBAC VERIFICATION ---")
            n_dk = session.run("MATCH (d:DieuKhoan) WHERE d.allowed_roles IS NOT NULL RETURN count(d) AS c").single()['c']
            n_vb = session.run("MATCH (v:VanBan) WHERE v.allowed_roles IS NOT NULL RETURN count(v) AS c").single()['c']
            print(f"[+] Total DieuKhoan nodes tagged with allowed_roles: {n_dk}")
            print(f"[+] Total VanBan nodes tagged with allowed_roles: {n_vb}")

            # Inspect sample VanBan & linked DieuKhoan
            sample_res = session.run("""
                MATCH (v:VanBan)-[:CONTAINS]->(d:DieuKhoan)
                WHERE v.allowed_roles IS NOT NULL AND d.allowed_roles IS NOT NULL
                RETURN v.id AS doc_id, v.allowed_roles AS doc_roles, d.id AS chunk_id, d.allowed_roles AS chunk_roles
                LIMIT 3
            """)
            print("\n--- SAMPLE GRAPH NODE ROLES ---")
            for record in sample_res:
                print(f"Doc ID: {record['doc_id']} (Roles: {record['doc_roles']}) -> Chunk ID: {record['chunk_id']} (Roles: {record['chunk_roles']})")

        driver.close()
    else:
        print("[+] Offline mode fallback complete. (CSV file chunks_secure.csv is ready for memory search)")

    print("\n[+] Secure Knowledge Graph loading process completed.")

if __name__ == "__main__":
    main()
