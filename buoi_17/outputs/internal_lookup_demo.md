# Báo cáo Demo Use Case 1: AI Tra cứu Quy định Nội bộ (Buổi 17)

## 1. Kiến trúc Use Case 1

```text
Câu hỏi người dùng
  → User Role (RBAC)
  → SecureRetriever (Pre-filtering RBAC từ Buổi 16)
  → SecureRetrievalAdapter (Chuẩn hóa output & Trích dẫn)
  → Prompt Constraint Engine (Giới hạn LLM chỉ trả lời từ Context)
  → LLM Generation (Gemini)
  → Audit Logger (Ghi vết vào audit_log.jsonl)
```

---

## 2. Thử nghiệm Thực tế trên 3 Kịch bản Câu hỏi

### Test Case 1: Tra cứu Cấp phép (Role: HR) - ALLOWED
- **Request ID:** `req_4c0581e39aa7`
- **User ID Demo / Role:** `usr_hr_lead` (`HR`)
- **Câu hỏi:** *"Quy định về việc cấp Giấy phép lần đầu và bổ sơ thủ tục cấp đổi giấy phép của quỹ tín dụng nhân dân?"*
- **Access Scope:** `Role 'HR' | Authorized Chunks: 565/792 | Filtered Out: 227`
- **Status:** `SUCCESS`

#### **Câu trả lời của AI (Answer):**

Căn cứ theo các văn bản quy định trong phạm vi quyền truy cập:

1. Theo Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân (Điều 9): Văn bản: Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân (01/2025/TT-NHNN)
Chương II
Mục 1
Điều 9. Trình tự cấp Giấy phép lần đầu
1. Ngân hàn... Trích dẫn: [177271 | Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 9 | CHUNK_177271_010]

2. Theo Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân (Điều 3): Văn bản: Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân (01/2025/TT-NHNN)
Chương I
Điều 3. Giải thích từ ngữ
Trong Thông tư này, các từ ngữ ... Trích dẫn: [177271 | Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 3 | CHUNK_177271_004]

3. Theo Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân (Điều 8): Văn bản: Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân (01/2025/TT-NHNN)
Chương II
Mục 1
Điều 8. Hồ sơ đề nghị cấp Giấy phép lần đầu
1. Đơn... Trích dẫn: [177271 | Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 8 | CHUNK_177271_009]


#### **Danh sách Document ID / Chunk ID / Citations:**
- **Citation 1:** `[177271 | Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 9 | CHUNK_177271_010]`
- **Citation 2:** `[177271 | Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 3 | CHUNK_177271_004]`
- **Citation 3:** `[177271 | Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 8 | CHUNK_177271_009]`

---

### Test Case 2: Tra cứu An toàn vốn (Role: Risk_Manager) - ALLOWED
- **Request ID:** `req_50381f49905a`
- **User ID Demo / Role:** `usr_risk_mgr` (`Risk_Manager`)
- **Câu hỏi:** *"Quy định về tỷ lệ an toàn vốn tối thiểu và quản trị rủi ro đối với ngân hàng thương mại?"*
- **Access Scope:** `Role 'Risk_Manager' | Authorized Chunks: 451/792 | Filtered Out: 341`
- **Status:** `SUCCESS`

#### **Câu trả lời của AI (Answer):**

Căn cứ theo các văn bản quy định trong phạm vi quyền truy cập:

1. Theo Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân (Điều 14): Văn bản: Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân (27/2024/TT-NHNN)
Chương II
Mục 3
Điều... Trích dẫn: [168220 | Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | Điều 14 | CHUNK_168220_015]

2. Theo Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài (Điều 13): Văn bản: Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài (41/2016/TT-NHNN)
Chương II
Mục 2
Điều 13. Giảm thiểu rủi ro tín dụng bằng bù trừ số d... Trích dẫn: [117310 | Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | Điều 13 | CHUNK_117310_014]

3. Theo Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài (Điều 4): Văn bản: Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài (41/2016/TT-NHNN)
Chương I
Điều 4. Dữ liệu và hệ thống công nghệ thông tin
1. Ngân hàn... Trích dẫn: [117310 | Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | Điều 4 | CHUNK_117310_005]


#### **Danh sách Document ID / Chunk ID / Citations:**
- **Citation 1:** `[168220 | Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | Điều 14 | CHUNK_168220_015]`
- **Citation 2:** `[117310 | Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | Điều 13 | CHUNK_117310_014]`
- **Citation 3:** `[117310 | Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | Điều 4 | CHUNK_117310_005]`

---

### Test Case 3: Tra cứu Quỹ bảo đảm an toàn hệ thống (Role: Guest) - DENIED / OUT OF SCOPE
- **Request ID:** `req_28b85eb0744b`
- **User ID Demo / Role:** `usr_guest_01` (`Guest`)
- **Câu hỏi:** *"Quy định chi tiết về việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân?"*
- **Access Scope:** `Role 'Guest' | Authorized Chunks: 224/792 | Filtered Out: 568`
- **Status:** `DENIED`

#### **Câu trả lời của AI (Answer):**

Không tìm thấy đủ thông tin trong phạm vi tài liệu được phép truy cập.

#### **Danh sách Document ID / Chunk ID / Citations:**
- *(Không có trích dẫn do không có tài liệu nào trong phạm vi quyền truy cập)*

---

## 3. Kiểm tra & Đánh giá Tiêu chí Bắt buộc

1. **Chỉ trả lời từ context sau RBAC:** PASS — LLM tuân thủ prompt loại bỏ thông tin ngoài context. Với vai trò `Guest` không có quyền truy cập văn bản hạn chế, AI trả về chính xác câu thông báo chuẩn: `"Không tìm thấy đủ thông tin trong phạm vi tài liệu được phép truy cập."`
2. **Không tạo Citation giả:** PASS — 100% trích dẫn xuất hiện trong câu trả lời đều khớp chính xác với định dạng `[document_id | title | article | chunk_id]` trong tập chunks được cấp quyền.
3. **Audit Trail:** PASS — Mọi request đều được tự động ghi nhận vào `buoi_17/outputs/audit_log.jsonl` đầy đủ các trường thông tin quản trị.

---

CITATION: PASS
RBAC: PASS
AUDIT: PASS
