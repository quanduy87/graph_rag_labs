import os
import sys
import json
import pandas as pd

# Add src to python path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(BASE_DIR, "src"))

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from config import SYSTEM_ROLES

def assign_roles(row: pd.Series) -> str:
    """
    Determines allowed_roles string (comma-separated) for a given document chunk based on content keywords.
    """
    text = str(row.get("text", "")).lower()
    title = str(row.get("title", "")).lower()
    doc_id = str(row.get("document_id", "")).lower()
    combined = f"{doc_id} {title} {text}"

    # HR & Personnel Sensitive Keywords
    hr_keywords = ["nhân sự", "lương", "bổ nhiệm", "tuyển dụng", "kỷ luật", "đánh giá kpi", "trợ cấp", "thưởng", "bảo hiểm", "ngạch bậc"]
    # Risk & Credit Sensitive Keywords
    risk_keywords = ["rủi ro", "tín dụng", "nợ xấu", "hạn mức", "dự phòng", "rửa tiền", "thanh khoản", "phê duyệt vay", "xử lý nợ"]
    # Tech & IT Security
    tech_keywords = ["an toàn thông tin", "tấn công mạng", "rò rỉ dữ liệu", "khôi phục sự cố"]

    is_hr = any(kw in combined for kw in hr_keywords)
    is_risk = any(kw in combined for kw in risk_keywords)
    is_tech = any(kw in combined for kw in tech_keywords)

    roles = set()
    roles.add("Admin") # Admin always has access

    if is_hr:
        roles.add("HR")
        # Executive HR compensation & disciplinary is HR/Admin only
        if any(kw in combined for kw in ["lương", "kỷ luật", "ngạch bậc", "thưởng"]):
            pass
        else:
            roles.add("Staff")
    elif is_risk:
        roles.add("Risk_Manager")
        roles.add("Staff")
    elif is_tech:
        roles.add("Risk_Manager")
    else:
        # General / Public documents are accessible to everyone
        roles.update(["HR", "Risk_Manager", "Staff", "Guest"])

    # Return comma-separated sorted string
    sorted_roles = sorted(list(roles), key=lambda x: SYSTEM_ROLES.index(x) if x in SYSTEM_ROLES else 99)
    return ",".join(sorted_roles)

def main():
    print("[*] Starting Security Tagging Process...")
    norm_csv = os.path.join(BASE_DIR, "data", "processed", "chunks_normalized.csv")
    sec_csv = os.path.join(BASE_DIR, "data", "processed", "chunks_secure.csv")

    if not os.path.exists(norm_csv):
        print(f"[!] Error: {norm_csv} not found.")
        return

    df = pd.read_csv(norm_csv, encoding="utf-8-sig")
    print(f"[+] Loaded {len(df)} chunks from {norm_csv}")

    # Assign allowed_roles
    df["allowed_roles"] = df.apply(assign_roles, axis=1)

    # Security Group classification for display
    def get_group(roles_str):
        roles = set(roles_str.split(","))
        if roles == {"Admin", "HR"}:
            return "HR_Strict"
        elif "Guest" in roles:
            return "Public_General"
        elif "Risk_Manager" in roles and "HR" not in roles:
            return "Risk_Internal"
        else:
            return "Internal_Restricted"

    df["security_group"] = df["allowed_roles"].apply(get_group)

    # Save to chunks_secure.csv
    df.to_csv(sec_csv, index=False, encoding="utf-8-sig")
    print(f"[+] Saved secure dataset with {len(df)} rows to {sec_csv}")

    # Validation Checks
    empty_roles = df["allowed_roles"].isna().sum() + (df["allowed_roles"] == "").sum()
    print(f"\n--- VALIDATION RESULTS ---")
    print(f"Empty/Null allowed_roles count: {empty_roles}")
    assert empty_roles == 0, "Validation failed: Found rows without allowed_roles!"

    print("\n--- SECURITY GROUP DISTRIBUTION ---")
    group_counts = df["security_group"].value_counts()
    for grp, cnt in group_counts.items():
        print(f"  - {grp}: {cnt} chunks ({cnt/len(df)*100:.1f}%)")

    print("\n--- SAMPLE CHUNKS BY SECURITY LEVEL ---")
    samples = df.groupby("security_group").first().reset_index()
    for idx, row in samples.iterrows():
        print(f"\n[Sample {idx+1}] Security Group: {row['security_group']} | Allowed Roles: [{row['allowed_roles']}]")
        print(f"  Chunk ID: {row['chunk_id']} | Doc ID: {row.get('document_id', 'N/A')}")
        snippet = str(row['text'])[:150].replace('\n', ' ')
        print(f"  Snippet: {snippet}...")

    print("\n[+] Security tagging completed successfully!")

if __name__ == "__main__":
    main()
