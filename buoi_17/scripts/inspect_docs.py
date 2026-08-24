import os
import pandas as pd

def inspect():
    out_lines = []
    
    p16 = '../buoi_16/data/processed/chunks_secure.csv'
    if os.path.exists(p16):
        df16 = pd.read_csv(p16, encoding='utf-8-sig')
        out_lines.append("=== BUOI 16 CHUNKS_SECURE.CSV ===")
        out_lines.append(f"Total Chunks: {len(df16)}")
        docs = df16[['document_id', 'title', 'co_quan_ban_hanh']].drop_duplicates()
        out_lines.append(f"Unique Documents Count: {len(docs)}")
        for _, r in docs.iterrows():
            out_lines.append(f"Doc ID: {r['document_id']} | Title: {str(r['title'])[:60]} | Issuer: {r.get('co_quan_ban_hanh')}")

    p17_comb = 'data/chunks_combined_secure.csv'
    if os.path.exists(p17_comb):
        df17 = pd.read_csv(p17_comb, encoding='utf-8-sig')
        out_lines.append("\n=== BUOI 17 CHUNKS_COMBINED_SECURE.CSV ===")
        out_lines.append(f"Total Chunks: {len(df17)}")
        docs = df17[['document_id', 'title', 'co_quan_ban_hanh']].drop_duplicates()
        out_lines.append(f"Unique Documents Count: {len(docs)}")
        for _, r in docs.iterrows():
            out_lines.append(f"Doc ID: {r['document_id']} | Title: {str(r['title'])[:60]} | Issuer: {r.get('co_quan_ban_hanh')}")

    with open('outputs/inspect_docs_result.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(out_lines))
    print("Inspection written to outputs/inspect_docs_result.txt")

if __name__ == '__main__':
    inspect()
