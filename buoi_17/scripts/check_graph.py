import os
import sys
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

def check_graph():
    uri = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
    user = os.getenv('NEO4J_USERNAME', 'neo4j')
    password = os.getenv('NEO4J_PASSWORD', 'abcd1234')

    print("=== CHECKING NEO4J GRAPH DATABASE ===")
    try:
        from neo4j import GraphDatabase
        driver = GraphDatabase.driver(uri, auth=(user, password))
        with driver.session() as session:
            res1 = session.run("MATCH (n) RETURN count(n) AS cnt")
            node_cnt = res1.single()['cnt']
            print(f"Neo4j Total Nodes: {node_cnt}")

            res2 = session.run("MATCH ()-[r]->() RETURN type(r) AS rel_type, count(r) AS cnt")
            print("Neo4j Relationship Types:")
            for record in res2:
                print(f"  - {record['rel_type']}: {record['cnt']}")
        driver.close()
    except Exception as e:
        print(f"Neo4j is offline or error: {e}")

    print("\n=== CHECKING RELATIONSHIPS CSV FILES ===")
    candidates = [
        '../buoi_16/data/processed/relationships.csv',
        '../kb+hops/relationships.csv',
        '../../buoi 10/kb+hops/relationships.csv',
        'data/relationships.csv'
    ]
    for c in candidates:
        if os.path.exists(c):
            rdf = pd.read_csv(c, encoding='utf-8-sig')
            rel_col = 'relationship_type' if 'relationship_type' in rdf.columns else 'relationship'
            print(f"Found CSV '{c}' with {len(rdf)} rows. Rel types: {rdf[rel_col].unique() if rel_col in rdf.columns else list(rdf.columns)}")

if __name__ == '__main__':
    check_graph()
