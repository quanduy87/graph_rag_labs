import os
import sys
from cryptography.fernet import Fernet

def run_encryption_demo():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    key_file = os.path.join(base_dir, 'secret_demo.key')
    input_audit_file = os.path.join(base_dir, 'outputs', 'audit_log.jsonl')
    encrypted_file = os.path.join(base_dir, 'outputs', 'audit_log.jsonl.enc')
    report_file = os.path.join(base_dir, 'outputs', 'encryption_demo_report.md')

    # 1. Key Generation / Loading (No hardcoded keys)
    if os.path.exists(key_file):
        with open(key_file, 'rb') as f:
            key = f.read()
    else:
        key = Fernet.generate_key()
        with open(key_file, 'wb') as f:
            f.write(key)

    cipher = Fernet(key)

    # Ensure source file exists
    if not os.path.exists(input_audit_file):
        raise FileNotFoundError(f"Source file not found: {input_audit_file}")

    # Read original plaintext
    with open(input_audit_file, 'rb') as f:
        original_bytes = f.read()

    # 2. Encryption
    encrypted_bytes = cipher.encrypt(original_bytes)
    with open(encrypted_file, 'wb') as f:
        f.write(encrypted_bytes)

    encrypt_pass = os.path.exists(encrypted_file) and os.path.getsize(encrypted_file) > 0

    # 3. Decryption and Matching
    with open(encrypted_file, 'rb') as f:
        read_encrypted_bytes = f.read()

    decrypted_bytes = cipher.decrypt(read_encrypted_bytes)
    decrypt_match_pass = (decrypted_bytes == original_bytes)

    # Verification status flags
    encrypt_status = "PASS" if encrypt_pass else "FAIL"
    decrypt_status = "PASS" if decrypt_match_pass else "FAIL"

    # 4. Generate Report
    report_md = f"""# Báo cáo Demo Encryption Data At-Rest (Buổi 17)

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

- **File dữ liệu nguồn:** `buoi_17/outputs/audit_log.jsonl` (Dung lượng: `{len(original_bytes)}` bytes)
- **File sau khi mã hóa:** `buoi_17/outputs/audit_log.jsonl.enc` (Dung lượng: `{len(encrypted_bytes)}` bytes)
- **Kết quả kiểm tra mã hóa:** `{encrypt_status}`
- **Kết quả đối chiếu giải mã (Decryption Match):** `{decrypt_status}` (100% khớp khớp chính xác theo từng byte dữ liệu gốc).
- **Dữ liệu nguồn:** Giữ nguyên trạng, không bị chỉnh sửa hay làm biến đổi.

---

## 4. Đoạn mã minh họa kết quả mở khóa (Preview)

```json
{decrypted_bytes.decode('utf-8').splitlines()[0]}
```

---

ENCRYPT: {encrypt_status}
DECRYPT MATCH: {decrypt_status}
PRODUCTION READY: NO
"""

    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report_md)

    print("Encryption Demo Finished Successfully.")
    print(f"- Encrypted File: {encrypted_file}")
    print(f"- Decrypt Match: {decrypt_match_pass}")
    print(f"- Report Written: {report_file}")

    return encrypt_status, decrypt_status

if __name__ == '__main__':
    run_encryption_demo()
