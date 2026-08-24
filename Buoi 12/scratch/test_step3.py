import os
import sys
import json
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

sys.stdout.reconfigure(encoding='utf-8')
load_dotenv()

client = genai.Client()

class EntityItem(BaseModel):
    entity: str = Field(description="Tên thực thể (ví dụ: 'Ngân hàng Nhà nước Việt Nam', 'Ngân hàng thương mại', 'Nguyễn Văn Bình', 'Tín dụng')")
    entity_type: str = Field(description="Loại thực thể, BẮT BUỘC chỉ chọn 1 trong 4 loại: 'CoQuan', 'NguoiKy', 'DoiTuongApDung', 'LinhVuc'")
    confidence: float = Field(description="Mức độ tin cậy từ 0.70 đến 0.98")
    evidence: str = Field(description="Câu hoặc cụm từ trích từ văn bản làm bằng chứng trực tiếp cho thực thể này.")

class DocumentEnrichment(BaseModel):
    co_quan_ban_hanh: str = Field(default="", description="Cơ quan ban hành văn bản nếu chưa rõ trong metadata")
    nguoi_ky: str = Field(default="", description="Họ tên người ký văn bản nếu chưa rõ trong metadata")
    linh_vuc: str = Field(default="", description="Lĩnh vực pháp lý chính (ví dụ: 'Tín dụng', 'Bảo hiểm', 'Kiểm toán', 'Quản lý ngoại hối', 'Chứng khoán'...)")
    doi_tuong_ap_dung_list: list[str] = Field(default_factory=list, description="Danh sách các đối tượng chịu sự điều chỉnh / áp dụng")
    entities: list[EntityItem] = Field(default_factory=list, description="Danh sách các thực thể thuộc 4 loại (CoQuan, NguoiKy, DoiTuongApDung, LinhVuc) kèm bằng chứng")

df = pd.read_csv('cleaned_documents.csv')

print(f"Loaded {len(df)} documents.")

# Test on 3 docs
for idx in range(min(3, len(df))):
    row = df.iloc[idx]
    doc_id = row['id']
    title = row['title']
    skh = row['so_ky_hieu']
    cq_raw = row['co_quan_ban_hanh']
    nk_raw = row['nguoi_ky']
    lv_raw = row['linh_vuc']
    content_clean = str(row['content_clean'])[:3500]

    prompt = f"""
Bạn là chuyên gia trích xuất tri thức pháp luật Việt Nam.
Hãy phân tích văn bản pháp luật sau và trích xuất thông tin:

THÔNG TIN VĂN BẢN:
- ID: {doc_id}
- Số ký hiệu: {skh}
- Tiêu đề: {title}
- Cơ quan ban hành gốc: {cq_raw}
- Người ký gốc: {nk_raw}
- Lĩnh vực gốc: {lv_raw}

NỘI DUNG VĂN BẢN (trích đoạn):
{content_clean}

YÊU CẦU:
1. Trích xuất các thực thể thuộc 4 loại:
   - CoQuan (Cơ quan ban hành / cơ quan quản lý)
   - NguoiKy (Người ký / người có thẩm quyền)
   - DoiTuongApDung (Đối tượng chịu sự điều chỉnh)
   - LinhVuc (Lĩnh vực pháp lý)
2. MỖI THỰC THỂ BẮT BUỘC PHẢI CÓ EVIDENCE (trích đoạn câu chứa bằng chứng từ nội dung văn bản). Nếu không có bằng chứng, KHÔNG tạo thực thể đó.
3. Bổ sung co_quan_ban_hanh, nguoi_ky, linh_vuc nếu metadata gốc bị thiếu hoặc là 'Chưa phân loại'.
"""

    try:
        response = client.models.generate_content(
            model='gemini-3.6-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type='application/json',
                response_schema=DocumentEnrichment,
                temperature=0.1
            )
        )

        res_data = json.loads(response.text)
        print(f"\n=== DOC ID {doc_id} ({skh}) ===")
        print("Co quan (gốc -> gemini):", cq_raw, "->", res_data.get('co_quan_ban_hanh'))
        print("Nguoi ky (gốc -> gemini):", nk_raw, "->", res_data.get('nguoi_ky'))
        print("Linh vuc (gốc -> gemini):", lv_raw, "->", res_data.get('linh_vuc'))
        print("Doi tuong ap dung:", res_data.get('doi_tuong_ap_dung_list'))
        print("Entities count:", len(res_data.get('entities', [])))
        for e in res_data.get('entities', [])[:3]:
            print(f"  + [{e['entity_type']}] {e['entity']} (conf: {e['confidence']}) | ev: {e['evidence'][:80]}...")
    except Exception as err:
        print(f"Error doc {doc_id}: {err}")
