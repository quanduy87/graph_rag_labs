# Báo cáo Demo Encryption Data At-Rest (Buổi 17)

## 1. Tổng quan & Mục tiêu

- **Mục tiêu:** Minh họa cơ chế mã hóa dữ liệu nhạy cảm ở trạng thái lưu trữ (data-at-rest encryption) cho file audit log (`audit_log.jsonl`).
- **Phạm vi:** Đây là bản thử nghiệm nhỏ (PoC / Demo). **Không tuyên bố production-ready.**
- **Thư viện sử dụng:** `cryptography.fernet` (Sử dụng chuẩn AES-128 trong chế độ CBC kết hợp với mã xác thực thông điệp HMAC-SHA256).

---

## 2. Quản lý Khóa Mã hóa (Key Management)

- **Nguyên tắc không hard-code:** Khóa mã hóa được sinh ngẫu nhiên và lưu tại file `buoi_17/secret_demo.key`. Không chứa bất kỳ chuỗi khóa hard-coded nào trong mã nguồn Python.
- **Bảo mật Git:** File `*.key` đã được thêm vào `.gitignore` tại `buoi_17/.gitignore` để tránh việc vô tình commit khóa bí mật lên repository.

---

## 3. Kết quả Mã hóa & Giải mã (Encryption Walkthrough)

- **File dữ liệu nguồn:** `buoi_17/outputs/audit_log.jsonl` (Dung lượng: `3627` bytes)
- **File sau khi mã hóa:** `buoi_17/outputs/audit_log.jsonl.enc` (Dung lượng: `4920` bytes)
- **Kết quả kiểm tra mã hóa:** `PASS`
- **Kết quả đối chiếu giải mã (Decryption Match):** `PASS` (100% khớp khớp chính xác theo từng byte dữ liệu gốc).
- **Dữ liệu nguồn:** Giữ nguyên trạng, không bị chỉnh sửa hay làm biến đổi.

---

## 4. Đoạn mã minh họa kết quả mở khóa (Preview)

```json
{"timestamp_utc": "2026-08-21T13:52:13Z", "request_id": "req_5cb3712f8084", "user_id_demo": "usr_hr_head", "user_role": "HR", "action": "RETRIEVAL_QUERY", "query": "Quy trình tuyển dụng và cấp phép nhân sự ngân hàng", "retrieval_method": "Hybrid + Rerank", "retrieved_document_ids": ["173695", "6e689cd0-6f81-11f1-94d6-fd5d6d5ff793", "177271"], "retrieved_chunk_ids": ["CHUNK_177271_009", "CHUNK_177271_010", "CHUNK_173695_015", "CHUNK_6e689cd0-6f81-11f1-94d6-fd5d6d5ff793_015", "CHUNK_173695_012"], "citation_ids": ["[177271 | Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 8 | CHUNK_177271_009]", "[177271 | Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 9 | CHUNK_177271_010]", "[173695 | Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Điều 14 | CHUNK_173695_015]", "[6e689cd0-6f81-11f1-94d6-fd5d6d5ff793 | Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Điều 14 | CHUNK_6e689cd0-6f81-11f1-94d6-fd5d6d5ff793_015]", "[173695 | Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Điều 11 | CHUNK_173695_012]"], "rbac_filtered_out_count": 227, "status": "SUCCESS"}
```

---

ENCRYPT: PASS
DECRYPT MATCH: PASS
PRODUCTION READY: NO
