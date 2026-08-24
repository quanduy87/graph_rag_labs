import os
import sys
import re
import pandas as pd

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def sanitize_filename(name):
    # Replace characters that are invalid in Windows filenames: \ / : * ? " < > |
    sanitized = re.sub(r'[\\/*?:"<>|]', '_', str(name)).strip()
    return sanitized

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "outputs")
    wiki_dir = os.path.join(base_dir, "wiki")
    
    entities_path = os.path.join(output_dir, "entities.csv")
    relations_path = os.path.join(output_dir, "relations.csv")
    
    if not os.path.exists(entities_path) or not os.path.exists(relations_path):
        print("LỖI: Chưa có entities.csv hoặc relations.csv. Vui lòng chạy build_entities.py trước.")
        return
        
    entities_df = pd.read_csv(entities_path).fillna('')
    relations_df = pd.read_csv(relations_path).fillna('')
    
    # Create wiki subdirectories
    risks_dir = os.path.join(wiki_dir, "risks")
    controls_dir = os.path.join(wiki_dir, "controls")
    events_dir = os.path.join(wiki_dir, "events")
    
    for d in [wiki_dir, risks_dir, controls_dir, events_dir]:
        os.makedirs(d, exist_ok=True)
        
    # Map entity id -> entity info and title/filename
    entity_map = {}
    filename_map = {}
    
    for _, row in entities_df.iterrows():
        eid = row['id']
        etype = row['type']
        name = row['name']
        
        if etype == "RuiRo":
            fname = sanitize_filename(f"{eid} - {name}")
        elif etype == "KiemSoat":
            fname = sanitize_filename(f"{eid} - {name}")
        elif etype == "SuKienRuiRo":
            fname = sanitize_filename(f"{eid} - {name}")
        else:
            fname = sanitize_filename(f"{eid} - {name}")
            
        entity_map[eid] = row.to_dict()
        filename_map[eid] = fname

    total_pages = 0
    total_wikilinks = 0
    
    # Map relations
    # incoming/outgoing relations for each entity
    # rel: source_id, relationship_type, target_id, source, evidence_quote, confidence, verification_status, data_origin
    rel_by_source = {}
    rel_by_target = {}
    
    for _, r in relations_df.iterrows():
        src = r['source_id']
        tgt = r['target_id']
        rel_by_source.setdefault(src, []).append(r.to_dict())
        rel_by_target.setdefault(tgt, []).append(r.to_dict())
        
    # 1. Build RuiRo Pages
    risks_df = entities_df[entities_df['type'] == 'RuiRo']
    for _, row in risks_df.iterrows():
        eid = row['id']
        fname = filename_map[eid]
        filepath = os.path.join(risks_dir, f"{fname}.md")
        
        content = []
        content.append("---")
        content.append(f"id: {eid}")
        content.append("type: RuiRo")
        content.append(f"verification_status: {row['verification_status']}")
        content.append(f"data_origin: {row['data_origin']}")
        content.append("---\n")
        
        content.append(f"# {eid} - {row['name']}\n")
        content.append("## Thông tin cơ bản")
        content.append(f"- **Mã rủi ro**: {eid}")
        content.append(f"- **Danh mục**: {row['category']}")
        content.append(f"- **Mức độ rủi ro tiềm ẩn (Inherent)**: {row['inherent_level']}")
        content.append(f"- **Mức độ rủi ro còn lại (Residual)**: {row['residual_level']}")
        content.append(f"- **Mã đơn vị sở hữu**: `{row['owner_unit_id']}`\n")
        
        content.append("## Diễn giải Diễn biến Rủi ro")
        content.append(f"- **Mô tả**: {row['description']}")
        content.append(f"- **Nguyên nhân (Cause)**: {row['cause']}")
        content.append(f"- **Sự kiện (Event)**: {row['event']}")
        content.append(f"- **Hậu quả (Impact)**: {row['impact']}\n")
        
        content.append("## Kiểm soát giảm thiểu (Controls)")
        # Incoming MITIGATES relations (KiemSoat -> RuiRo)
        incoming_rel = rel_by_target.get(eid, [])
        mitigating_ctrls = [r for r in incoming_rel if r['relationship_type'] == 'MITIGATES']
        
        if mitigating_ctrls:
            for r in mitigating_ctrls:
                ctrl_id = r['source_id']
                ctrl_fname = filename_map.get(ctrl_id, ctrl_id)
                content.append(f"- [[{ctrl_fname}]]")
                content.append(f"  - **Relationship**: `{r['relationship_type']}`")
                content.append(f"  - **Bằng chứng**: *{r['evidence_quote']}*")
                content.append(f"  - **Trạng thái**: `{r['verification_status']}`")
                total_wikilinks += 1
        else:
            content.append("- *Chưa có kiểm soát giảm thiểu nào được ghi nhận.*")
        content.append("")
        
        content.append("## Sự kiện rủi ro ghi nhận (Observed Events)")
        # Outgoing OBSERVED_AS relations (RuiRo -> SuKienRuiRo)
        outgoing_rel = rel_by_source.get(eid, [])
        observed_events = [r for r in outgoing_rel if r['relationship_type'] == 'OBSERVED_AS']
        
        if observed_events:
            for r in observed_events:
                ev_id = r['target_id']
                ev_fname = filename_map.get(ev_id, ev_id)
                content.append(f"- [[{ev_fname}]]")
                content.append(f"  - **Relationship**: `{r['relationship_type']}`")
                content.append(f"  - **Bằng chứng**: *{r['evidence_quote']}*")
                content.append(f"  - **Trạng thái**: `{r['verification_status']}`")
                total_wikilinks += 1
        else:
            content.append("- *Chưa phát hiện sự kiện rủi ro thực tế.*")
        content.append("")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("\n".join(content))
        total_pages += 1

    # 2. Build KiemSoat Pages
    ctrls_df = entities_df[entities_df['type'] == 'KiemSoat']
    for _, row in ctrls_df.iterrows():
        eid = row['id']
        fname = filename_map[eid]
        filepath = os.path.join(controls_dir, f"{fname}.md")
        
        content = []
        content.append("---")
        content.append(f"id: {eid}")
        content.append("type: KiemSoat")
        content.append(f"verification_status: {row['verification_status']}")
        content.append(f"data_origin: {row['data_origin']}")
        content.append("---\n")
        
        content.append(f"# {eid} - {row['name']}\n")
        content.append("## Thông tin cơ bản")
        content.append(f"- **Mã kiểm soát**: {eid}")
        content.append(f"- **Loại kiểm soát**: {row['control_type']}")
        content.append(f"- **Tần suất**: {row['frequency']}")
        content.append(f"- **Mã vai trò phụ trách**: `{row['owner_role_id']}`")
        content.append(f"- **Hiệu lực kiểm soát**: {row['effectiveness']}\n")
        
        content.append("## Rủi ro giảm thiểu (Mitigated Risks)")
        outgoing_rel = rel_by_source.get(eid, [])
        mitigated_risks = [r for r in outgoing_rel if r['relationship_type'] == 'MITIGATES']
        
        if mitigated_risks:
            for r in mitigated_risks:
                risk_id = r['target_id']
                risk_fname = filename_map.get(risk_id, risk_id)
                content.append(f"- [[{risk_fname}]]")
                content.append(f"  - **Relationship**: `{r['relationship_type']}`")
                content.append(f"  - **Bằng chứng**: *{r['evidence_quote']}*")
                content.append(f"  - **Trạng thái**: `{r['verification_status']}`")
                total_wikilinks += 1
        else:
            content.append("- *Chưa gán giảm thiểu cho rủi ro nào.*")
        content.append("")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("\n".join(content))
        total_pages += 1

    # 3. Build SuKienRuiRo Pages
    events_df = entities_df[entities_df['type'] == 'SuKienRuiRo']
    for _, row in events_df.iterrows():
        eid = row['id']
        fname = filename_map[eid]
        filepath = os.path.join(events_dir, f"{fname}.md")
        
        content = []
        content.append("---")
        content.append(f"id: {eid}")
        content.append("type: SuKienRuiRo")
        content.append(f"verification_status: {row['verification_status']}")
        content.append(f"data_origin: {row['data_origin']}")
        content.append("---\n")
        
        content.append(f"# {row['name']}\n")
        content.append("## Thông tin sự kiện")
        content.append(f"- **Mã sự kiện**: {eid}")
        content.append(f"- **Thời gian xảy ra**: {row['occurred_at']}")
        content.append(f"- **Thời gian phát hiện**: {row['discovered_at']}")
        content.append(f"- **Mức độ nghiêm trọng**: {row['severity']}")
        content.append(f"- **Tổn thất ước tính (VND)**: {row['loss_amount_vnd']}")
        content.append(f"- **Mô tả**: {row['description']}\n")
        
        content.append("## Rủi ro liên quan (Parent Risk)")
        incoming_rel = rel_by_target.get(eid, [])
        parent_risks = [r for r in incoming_rel if r['relationship_type'] == 'OBSERVED_AS']
        
        if parent_risks:
            for r in parent_risks:
                risk_id = r['source_id']
                risk_fname = filename_map.get(risk_id, risk_id)
                content.append(f"- [[{risk_fname}]]")
                content.append(f"  - **Relationship**: `{r['relationship_type']}`")
                content.append(f"  - **Bằng chứng**: *{r['evidence_quote']}*")
                content.append(f"  - **Trạng thái**: `{r['verification_status']}`")
                total_wikilinks += 1
        elif row['risk_id']:
            risk_id = row['risk_id']
            risk_fname = filename_map.get(risk_id, risk_id)
            content.append(f"- [[{risk_fname}]]")
            total_wikilinks += 1
        else:
            content.append("- *Chưa xác định rủi ro gốc.*")
        content.append("")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("\n".join(content))
        total_pages += 1

    # 4. Build Home.md
    home_filepath = os.path.join(wiki_dir, "Home.md")
    home = []
    home.append("---")
    home.append("id: HOME")
    home.append("type: Dashboard")
    home.append("---")
    home.append("\n#  Wiki Risk Graph Dashboard\n")
    home.append("Chào mừng đến với hệ thống **Wiki Risk Graph**. Đây là kho tri thức dạng đồ thị biểu diễn mối quan hệ giữa các **Kiểm soát (Controls)**, **Rủi ro (Risks)**, và **Sự kiện rủi ro (Risk Events)**.\n")
    
    home.append("## 📊 Thống kê Tổng quan (Graph Statistics)")
    home.append(f"- **Tổng số Node (Entities)**: {len(entities_df)}")
    home.append(f"  - 🔴 **Rủi ro (RuiRo)**: {len(risks_df)} trang")
    home.append(f"  - 🛡️ **Kiểm soát (KiemSoat)**: {len(ctrls_df)} trang")
    home.append(f"  - 💥 **Sự kiện rủi ro (SuKienRuiRo)**: {len(events_df)} trang")
    home.append(f"- **Tổng số Edge (Relations)**: {len(relations_df)}")
    home.append(f"  - 🔗 `MITIGATES`: {len(relations_df[relations_df['relationship_type']=='MITIGATES'])} quan hệ")
    home.append(f"  - 🔗 `OBSERVED_AS`: {len(relations_df[relations_df['relationship_type']=='OBSERVED_AS'])} quan hệ\n")
    
    home.append("## 📁 Danh mục Wiki Pages\n")
    
    home.append("### 🔴 Hồ sơ Rủi ro (Risk Profiles)")
    for _, row in risks_df.iterrows():
        eid = row['id']
        fname = filename_map[eid]
        home.append(f"- [[{fname}]] - *{row['name']}* ({row['inherent_level']})")
        total_wikilinks += 1
    home.append("")
    
    home.append("### 🛡️ Hoạt động Kiểm soát (Controls)")
    for _, row in ctrls_df.iterrows():
        eid = row['id']
        fname = filename_map[eid]
        home.append(f"- [[{fname}]] - *{row['name']}* ({row['control_type']})")
        total_wikilinks += 1
    home.append("")
    
    home.append("### 💥 Sự kiện Rủi ro (Risk Events)")
    for _, row in events_df.iterrows():
        eid = row['id']
        fname = filename_map[eid]
        home.append(f"- [[{fname}]] - *{row['description']}*")
        total_wikilinks += 1
    home.append("")
    
    home.append("##  Ví dụ đường đi liên kết trong Obsidian")
    home.append("```text")
    home.append("[[KS-001 - Đối soát tự động giao dịch và sổ cái]]")
    home.append("   └── MITIGATES ──> [[RR-001 - Giao dịch chuyển tiền bị hạch toán sai]]")
    home.append("                        └── OBSERVED_AS ──> [[SK-001 - Sự kiện SK-001 - Risk RR-001]]")
    home.append("```")
    
    with open(home_filepath, 'w', encoding='utf-8') as f:
        f.write("\n".join(home))
    total_pages += 1
    
    print("=" * 60)
    print(" BÁO CÁO SINH WIKI MARKDOWN (BUILD WIKI)")
    print("=" * 60)
    print(f"Tổng số trang Wiki đã tạo: {total_pages} (bao gồm Home.md)")
    print(f"  - wiki/risks/: {len(risks_df)} files")
    print(f"  - wiki/controls/: {len(ctrls_df)} files")
    print(f"  - wiki/events/: {len(events_df)} files")
    print(f"  - wiki/Home.md: 1 file")
    print(f"Tổng số Obsidian [[wikilink]] đã tạo: {total_wikilinks}")
    print("\nVí dụ đường đi 3 lớp node:")
    print("  [KiemSoat] KS-001 -> [RuiRo] RR-001 -> [SuKienRuiRo] SK-001")

if __name__ == "__main__":
    main()
