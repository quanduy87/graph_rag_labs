import sys
import pandas as pd
from scratch.test_dedup import cand_df_a

sys.stdout.reconfigure(encoding='utf-8')

print(f"Total candidates: {len(cand_df_a)}")
print("\nVerifying if target appears in evidence for all candidates:")
missing_target = 0
for idx, r in cand_df_a.iterrows():
    if r['target_so_ky_hieu'] not in r['evidence']:
        missing_target += 1
        print(f"FAILED: Target '{r['target_so_ky_hieu']}' not in evidence: '{r['evidence']}'")

print(f"Missing target in evidence count: {missing_target}")

print("\n--- SAMPLE 10 CANDIDATES ---")
for i, r in cand_df_a.head(10).reset_index().iterrows():
    print(f"[{i+1}] Source ID: {r['source_id']} ({r['source_so_ky_hieu']})")
    print(f"    Target:    {r['target_so_ky_hieu']}")
    print(f"    Trigger:   {r['trigger']}")
    print(f"    Evidence:  {r['evidence']}")
    print("-" * 50)
