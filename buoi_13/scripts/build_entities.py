import os
import sys
import pandas as pd

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def build_entities_and_relations():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    output_dir = os.path.join(base_dir, "outputs")
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Load source datasets
    rp_path = os.path.join(data_dir, "risk_profiles_seed.csv")
    ctrl_path = os.path.join(data_dir, "controls_seed.csv")
    ev_path = os.path.join(data_dir, "risk_events_seed.csv")
    rel_path = os.path.join(data_dir, "relationships_seed.csv")
    
    rp_df = pd.read_csv(rp_path)
    ctrl_df = pd.read_csv(ctrl_path)
    ev_df = pd.read_csv(ev_path)
    rel_df = pd.read_csv(rel_path)
    
    # 2. Build Entities List
    entities = []
    
    # Process RuiRo
    for _, row in rp_df.iterrows():
        entities.append({
            "id": row["id"],
            "type": "RuiRo",
            "name": row["name"],
            "description": row.get("description", ""),
            "source_file": "risk_profiles_seed.csv",
            "data_origin": row.get("data_origin", "SYNTHETIC"),
            "verification_status": row.get("verification_status", "VERIFIED"),
            "category": row.get("category", ""),
            "cause": row.get("cause", ""),
            "event": row.get("event", ""),
            "impact": row.get("impact", ""),
            "inherent_level": row.get("inherent_level", ""),
            "residual_level": row.get("residual_level", ""),
            "owner_unit_id": row.get("owner_unit_id", ""),
            "control_type": "",
            "frequency": "",
            "owner_role_id": "",
            "effectiveness": "",
            "risk_id": "",
            "occurred_at": "",
            "discovered_at": "",
            "severity": "",
            "loss_amount_vnd": ""
        })
        
    # Process KiemSoat
    for _, row in ctrl_df.iterrows():
        entities.append({
            "id": row["id"],
            "type": "KiemSoat",
            "name": row["name"],
            "description": row.get("name", ""),  # Fallback to name if description omitted
            "source_file": "controls_seed.csv",
            "data_origin": row.get("data_origin", "SYNTHETIC"),
            "verification_status": row.get("verification_status", "VERIFIED"),
            "category": "",
            "cause": "",
            "event": "",
            "impact": "",
            "inherent_level": "",
            "residual_level": "",
            "owner_unit_id": "",
            "control_type": row.get("control_type", ""),
            "frequency": row.get("frequency", ""),
            "owner_role_id": row.get("owner_role_id", ""),
            "effectiveness": row.get("effectiveness", ""),
            "risk_id": "",
            "occurred_at": "",
            "discovered_at": "",
            "severity": "",
            "loss_amount_vnd": ""
        })
        
    # Process SuKienRuiRo
    for _, row in ev_df.iterrows():
        entities.append({
            "id": row["id"],
            "type": "SuKienRuiRo",
            "name": f"Sự kiện {row['id']} - Risk {row['risk_id']}",
            "description": row.get("description", ""),
            "source_file": "risk_events_seed.csv",
            "data_origin": row.get("data_origin", "SYNTHETIC"),
            "verification_status": row.get("verification_status", "VERIFIED"),
            "category": "",
            "cause": "",
            "event": "",
            "impact": "",
            "inherent_level": "",
            "residual_level": "",
            "owner_unit_id": "",
            "control_type": "",
            "frequency": "",
            "owner_role_id": "",
            "effectiveness": "",
            "risk_id": row.get("risk_id", ""),
            "occurred_at": row.get("occurred_at", ""),
            "discovered_at": row.get("discovered_at", ""),
            "severity": row.get("severity", ""),
            "loss_amount_vnd": row.get("loss_amount_vnd", "")
        })
        
    entities_df = pd.DataFrame(entities)
    entities_out_path = os.path.join(output_dir, "entities.csv")
    entities_df.to_csv(entities_out_path, index=False, encoding="utf-8-sig")
    
    # 3. Process Relations
    rel_out_cols = [
        "source_id", "relationship_type", "target_id", "source",
        "evidence_quote", "confidence", "verification_status", "data_origin"
    ]
    relations_df = rel_df[rel_out_cols].copy()
    relations_out_path = os.path.join(output_dir, "relations.csv")
    relations_df.to_csv(relations_out_path, index=False, encoding="utf-8-sig")
    
    # 4. Verification & Reporting
    print("=" * 60)
    print(" BÁO CÁO CHUẨN HÓA THÀNH ENTITIES & RELATIONS (BUILD ENTITIES)")
    print("=" * 60)
    print(f"Đã ghi: {entities_out_path}")
    print(f"Đã ghi: {relations_out_path}\n")
    
    print("--- Thống kê Entities theo Type ---")
    type_counts = entities_df['type'].value_counts()
    for t_name, count in type_counts.items():
        print(f"  - {t_name}: {count} entities")
    print(f"  Total Entities: {len(entities_df)}\n")
    
    print("--- Thống kê Relations theo Relationship Type ---")
    rel_counts = relations_df['relationship_type'].value_counts()
    for r_name, count in rel_counts.items():
        print(f"  - {r_name}: {count} relations")
    print(f"  Total Relations: {len(relations_df)}\n")
    
    # Orphan check
    all_entity_ids = set(entities_df['id'])
    invalid_sources = set(relations_df['source_id']) - all_entity_ids
    invalid_targets = set(relations_df['target_id']) - all_entity_ids
    
    if invalid_sources or invalid_targets:
        print("LỖI: Phát hiện orphan reference trong relations.csv!")
        if invalid_sources:
            print(f"  - source_id không tồn tại: {invalid_sources}")
        if invalid_targets:
            print(f"  - target_id không tồn tại: {invalid_targets}")
    else:
        print(" THÀNH CÔNG: Không có orphan reference nào trong relations.csv!")

if __name__ == "__main__":
    build_entities_and_relations()
