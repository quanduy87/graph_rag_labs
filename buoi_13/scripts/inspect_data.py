import os
import sys
import pandas as pd

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def inspect():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    
    files = {
        "risk_profiles": os.path.join(data_dir, "risk_profiles_seed.csv"),
        "controls": os.path.join(data_dir, "controls_seed.csv"),
        "risk_events": os.path.join(data_dir, "risk_events_seed.csv"),
        "relationships": os.path.join(data_dir, "relationships_seed.csv"),
    }
    
    dfs = {}
    print("=" * 60)
    print(" BÁO CÁO KIỂM TRA DỮ LIỆU SEED (INSPECT DATA)")
    print("=" * 60)
    
    for key, filepath in files.items():
        if os.path.exists(filepath):
            df = pd.read_csv(filepath)
            dfs[key] = df
            print(f"\n--- FILE: {os.path.basename(filepath)} ---")
            print(f"Số dòng: {len(df)}")
            print(f"Tên các cột: {list(df.columns)}")
            print(f"Số lượng null theo cột:\n{df.isnull().sum().to_dict()}")
            print(f"Số dòng duplicate: {df.duplicated().sum()}")
        else:
            print(f"LỖI: Không tìm thấy file {filepath}")

    rp_df = dfs.get("risk_profiles")
    ctrl_df = dfs.get("controls")
    ev_df = dfs.get("risk_events")
    rel_df = dfs.get("relationships")

    print("\n" + "=" * 60)
    print(" KHÓA CHÍNH & KHÓA THAM CHIẾU")
    print("=" * 60)
    print(f"- risk_profiles: Primary Key = 'id' ({rp_df['id'].nunique()} unique IDs)")
    print(f"- controls: Primary Key = 'id' ({ctrl_df['id'].nunique()} unique IDs)")
    print(f"- risk_events: Primary Key = 'id' ({ev_df['id'].nunique()} unique IDs), Foreign Key = 'risk_id'")
    print(f"- relationships: Foreign Keys = 'source_id', 'target_id'")

    print("\n" + "=" * 60)
    print(" CÁC LOẠI RELATIONSHIP_TYPE TRONG relationships_seed.csv")
    print("=" * 60)
    rel_counts = rel_df['relationship_type'].value_counts().to_dict()
    for rel_type, count in rel_counts.items():
        print(f"- {rel_type}: {count} quan hệ")

    print("\n" + "=" * 60)
    print(" KIỂM TRA KHÓA THAM CHIẾU BỊ THIẾU (ORPHAN REFERENCES)")
    print("=" * 60)
    all_entity_ids = set(rp_df['id']).union(set(ctrl_df['id'])).union(set(ev_df['id']))
    
    # Check risk_events -> risk_profiles
    missing_risk_ids = set(ev_df['risk_id']) - set(rp_df['id'])
    print(f"- Risk Events trỏ tới Risk ID không tồn tại: {len(missing_risk_ids)} {missing_risk_ids}")
    
    # Check relationships source_id
    missing_sources = set(rel_df['source_id']) - all_entity_ids
    print(f"- Relationships source_id không tồn tại: {len(missing_sources)} {missing_sources}")
    
    # Check relationships target_id
    missing_targets = set(rel_df['target_id']) - all_entity_ids
    print(f"- Relationships target_id không tồn tại: {len(missing_targets)} {missing_targets}")

    # Check unmitigated risks & unassigned controls
    mitigated_risk_ids = set(rel_df[rel_df['relationship_type'] == 'MITIGATES']['target_id'])
    all_risk_ids = set(rp_df['id'])
    unmitigated_risks = all_risk_ids - mitigated_risk_ids
    print(f"- Rủi ro chưa có kiểm soát (Unmitigated Risks): {len(unmitigated_risks)} {sorted(list(unmitigated_risks))}")

    print("\n" + "=" * 60)
    print(" ĐÁNH GIÁ CẤU TRÚC ĐỒ THỊ & THIẾU DỮ LIỆU MASTER")
    print("=" * 60)
    print("1. Loại Node có thể tạo:")
    print("   - RuiRo (từ risk_profiles_seed.csv - 12 nodes)")
    print("   - KiemSoat (từ controls_seed.csv - 10 nodes)")
    print("   - SuKienRuiRo (từ risk_events_seed.csv - 12 nodes)")
    print("2. Loại Edge có thể tạo:")
    print("   - KiemSoat -[MITIGATES]-> RuiRo (10 edges)")
    print("   - RuiRo -[OBSERVED_AS]-> SuKienRuiRo (12 edges)")
    print("3. Dữ liệu chưa có / thiếu master data:")
    print("   - owner_unit_id (ví dụ DV-OPS, DV-CREDIT): Chỉ có mã đơn vị, CHƯA CÓ bảng mô tả chi tiết tên đơn vị.")
    print("   - owner_role_id (ví dụ VT-OPS-CONTROL): Chỉ có mã vai trò, CHƯA CÓ bảng mô tả tên vai trò.")
    print("   - Văn bản pháp lý (VanBan), Điều khoản (DieuKhoan), Quy trình (QuyTrinh) chưa xuất hiện trong dataset MVP.")

if __name__ == "__main__":
    inspect()
