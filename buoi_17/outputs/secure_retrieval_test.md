# Báo cáo Kiểm thử Secure Retrieval (Buổi 17)

## 1. Mẫu Chuẩn hóa Output của `SecureRetrievalAdapter`

`buoi_17/scripts/secure_retrieval_adapter.py` tái sử dụng nguyên trạng `SecureRetriever` của Buổi 16 và chuẩn hóa kết quả thành các trường bắt buộc:

- `rank`: Thứ tự xếp hạng kết quả (1..N)
- `chunk_id`: Định danh duy nhất của chunk
- `document_id`: Định danh văn bản chứa chunk
- `title`: Tên văn bản quy định
- `article`: Điều khoản văn bản
- `citation`: Trích dẫn đầy đủ định dạng `[document_id | title | article | chunk_id]`
- `allowed_roles`: Danh sách quyền được cấp trong dữ liệu
- `access_decision`: Quyết định truy cập (`ALLOWED` / `DENIED`)
- `retrieval_method`: Thuật toán tìm kiếm sử dụng (`Hybrid + Rerank`, `BM25`, `Dense`, `Graph Cypher`)

---

## 2. Kết quả Thử nghiệm 4 Tiêu chí Bảo mật & Trích dẫn

- **Query thử nghiệm:** `Quy định về bảo mật thông tin, quản trị rủi ro hệ thống và chế độ làm việc nhân sự`
- **Dữ liệu nguồn:** `../buoi_16/data/processed/chunks_secure.csv`

### Bảng tổng hợp kiểm thử theo Role:

| User Role | Số Chunk Có Quyền | Số Chunk Bị Loại (Filtered Out) | Số Result Trả Về | Unauthorized Count | Metadata Missing Count | Kết quả Quyền |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Admin** | `792` | `0` | `5` | `0` | `0` | **PASS** |
| **HR** | `565` | `227` | `5` | `0` | `0` | **PASS** |
| **Risk_Manager** | `451` | `341` | `5` | `0` | `0` | **PASS** |
| **Staff** | `764` | `28` | `5` | `0` | `0` | **PASS** |
| **Guest** | `224` | `568` | `5` | `0` | `0` | **PASS** |

---

## 3. Chi tiết Output Chuẩn hóa theo từng Role

### Role: **Admin**
- **Total Authorized Chunks:** `792`
- **Filtered Out Chunks:** `0`
- **Retrieved Chunks:** `5`

#### Rank 1: Chunk `CHUNK_177271_009`
- **Document ID:** `177271`
- **Title:** Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân
- **Article:** `Điều 8`
- **Citation:** `[177271 | Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 8 | CHUNK_177271_009]`
- **Allowed Roles:** `Admin,HR,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.385505`

#### Rank 2: Chunk `CHUNK_168220_027`
- **Document ID:** `168220`
- **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân
- **Article:** `Điều 26`
- **Citation:** `[168220 | Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | Điều 26 | CHUNK_168220_027]`
- **Allowed Roles:** `Admin,Risk_Manager,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.3764`

#### Rank 3: Chunk `CHUNK_173695_012`
- **Document ID:** `173695`
- **Title:** Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài
- **Article:** `Điều 11`
- **Citation:** `[173695 | Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Điều 11 | CHUNK_173695_012]`
- **Allowed Roles:** `Admin,HR,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.371001`

#### Rank 4: Chunk `CHUNK_173695_015`
- **Document ID:** `173695`
- **Title:** Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài
- **Article:** `Điều 14`
- **Citation:** `[173695 | Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Điều 14 | CHUNK_173695_015]`
- **Allowed Roles:** `Admin,HR,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.37066`

#### Rank 5: Chunk `CHUNK_6e689cd0-6f81-11f1-94d6-fd5d6d5ff793_012`
- **Document ID:** `6e689cd0-6f81-11f1-94d6-fd5d6d5ff793`
- **Title:** Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài
- **Article:** `Điều 11`
- **Citation:** `[6e689cd0-6f81-11f1-94d6-fd5d6d5ff793 | Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Điều 11 | CHUNK_6e689cd0-6f81-11f1-94d6-fd5d6d5ff793_012]`
- **Allowed Roles:** `Admin,HR,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.363377`

### Role: **HR**
- **Total Authorized Chunks:** `565`
- **Filtered Out Chunks:** `227`
- **Retrieved Chunks:** `5`

#### Rank 1: Chunk `CHUNK_168220_018`
- **Document ID:** `168220`
- **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân
- **Article:** `Điều 17`
- **Citation:** `[168220 | Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | Điều 17 | CHUNK_168220_018]`
- **Allowed Roles:** `Admin,HR,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.393956`

#### Rank 2: Chunk `CHUNK_177271_009`
- **Document ID:** `177271`
- **Title:** Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân
- **Article:** `Điều 8`
- **Citation:** `[177271 | Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 8 | CHUNK_177271_009]`
- **Allowed Roles:** `Admin,HR,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.386133`

#### Rank 3: Chunk `CHUNK_173695_012`
- **Document ID:** `173695`
- **Title:** Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài
- **Article:** `Điều 11`
- **Citation:** `[173695 | Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Điều 11 | CHUNK_173695_012]`
- **Allowed Roles:** `Admin,HR,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.371001`

#### Rank 4: Chunk `CHUNK_173695_015`
- **Document ID:** `173695`
- **Title:** Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài
- **Article:** `Điều 14`
- **Citation:** `[173695 | Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Điều 14 | CHUNK_173695_015]`
- **Allowed Roles:** `Admin,HR,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.370757`

#### Rank 5: Chunk `CHUNK_6e689cd0-6f81-11f1-94d6-fd5d6d5ff793_012`
- **Document ID:** `6e689cd0-6f81-11f1-94d6-fd5d6d5ff793`
- **Title:** Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài
- **Article:** `Điều 11`
- **Citation:** `[6e689cd0-6f81-11f1-94d6-fd5d6d5ff793 | Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Điều 11 | CHUNK_6e689cd0-6f81-11f1-94d6-fd5d6d5ff793_012]`
- **Allowed Roles:** `Admin,HR,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.363389`

### Role: **Risk_Manager**
- **Total Authorized Chunks:** `451`
- **Filtered Out Chunks:** `341`
- **Retrieved Chunks:** `5`

#### Rank 1: Chunk `CHUNK_168220_027`
- **Document ID:** `168220`
- **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân
- **Article:** `Điều 26`
- **Citation:** `[168220 | Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | Điều 26 | CHUNK_168220_027]`
- **Allowed Roles:** `Admin,Risk_Manager,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.377768`

#### Rank 2: Chunk `CHUNK_177271_011`
- **Document ID:** `177271`
- **Title:** Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân
- **Article:** `Điều 10`
- **Citation:** `[177271 | Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 10 | CHUNK_177271_011]`
- **Allowed Roles:** `Admin,Risk_Manager,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.34969`

#### Rank 3: Chunk `CHUNK_117310_005`
- **Document ID:** `117310`
- **Title:** Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài
- **Article:** `Điều 4`
- **Citation:** `[117310 | Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | Điều 4 | CHUNK_117310_005]`
- **Allowed Roles:** `Admin,Risk_Manager,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.336261`

#### Rank 4: Chunk `CHUNK_117310_010`
- **Document ID:** `117310`
- **Title:** Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài
- **Article:** `Điều 9`
- **Citation:** `[117310 | Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | Điều 9 | CHUNK_117310_010]`
- **Allowed Roles:** `Admin,Risk_Manager,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.281889`

#### Rank 5: Chunk `CHUNK_117310_004`
- **Document ID:** `117310`
- **Title:** Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài
- **Article:** `Điều 3`
- **Citation:** `[117310 | Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | Điều 3 | CHUNK_117310_004]`
- **Allowed Roles:** `Admin,Risk_Manager,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.281812`

### Role: **Staff**
- **Total Authorized Chunks:** `764`
- **Filtered Out Chunks:** `28`
- **Retrieved Chunks:** `5`

#### Rank 1: Chunk `CHUNK_177271_009`
- **Document ID:** `177271`
- **Title:** Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân
- **Article:** `Điều 8`
- **Citation:** `[177271 | Thông tư số 01/2025/TT-NHNN Quy định về cấp Giấy phép lần đầu, cấp đổi Giấy phép của quỹ tín dụng nhân dân | Điều 8 | CHUNK_177271_009]`
- **Allowed Roles:** `Admin,HR,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.385629`

#### Rank 2: Chunk `CHUNK_168220_027`
- **Document ID:** `168220`
- **Title:** Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân
- **Article:** `Điều 26`
- **Citation:** `[168220 | Thông tư số 27/2024/TT-NHNN Quy định về việc ngân hàng hợp tác xã, việc trích nộp, quản lý và sử dụng Quỹ bảo đảm an toàn hệ thống quỹ tín dụng nhân dân | Điều 26 | CHUNK_168220_027]`
- **Allowed Roles:** `Admin,Risk_Manager,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.376587`

#### Rank 3: Chunk `CHUNK_173695_012`
- **Document ID:** `173695`
- **Title:** Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài
- **Article:** `Điều 11`
- **Citation:** `[173695 | Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Điều 11 | CHUNK_173695_012]`
- **Allowed Roles:** `Admin,HR,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.371001`

#### Rank 4: Chunk `CHUNK_173695_015`
- **Document ID:** `173695`
- **Title:** Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài
- **Article:** `Điều 14`
- **Citation:** `[173695 | Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Điều 14 | CHUNK_173695_015]`
- **Allowed Roles:** `Admin,HR,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.37066`

#### Rank 5: Chunk `CHUNK_6e689cd0-6f81-11f1-94d6-fd5d6d5ff793_012`
- **Document ID:** `6e689cd0-6f81-11f1-94d6-fd5d6d5ff793`
- **Title:** Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài
- **Article:** `Điều 11`
- **Citation:** `[6e689cd0-6f81-11f1-94d6-fd5d6d5ff793 | Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Điều 11 | CHUNK_6e689cd0-6f81-11f1-94d6-fd5d6d5ff793_012]`
- **Allowed Roles:** `Admin,HR,Staff`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.363257`

### Role: **Guest**
- **Total Authorized Chunks:** `224`
- **Filtered Out Chunks:** `568`
- **Retrieved Chunks:** `5`

#### Rank 1: Chunk `CHUNK_117310_021`
- **Document ID:** `117310`
- **Title:** Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài
- **Article:** `Điều 20`
- **Citation:** `[117310 | Thông tư số 41/2016/TT-NHNN Quy định tỷ lệ an toàn vốn đối với ngân hàng, chi nhánh ngân hàng nước ngoài | Điều 20 | CHUNK_117310_021]`
- **Allowed Roles:** `Admin,HR,Risk_Manager,Staff,Guest`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.230388`

#### Rank 2: Chunk `CHUNK_173695_022`
- **Document ID:** `173695`
- **Title:** Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài
- **Article:** `Điều 21`
- **Citation:** `[173695 | Thông tư số 56/2024/TT-NHNN Quy định hồ sơ, thủ tục cấp Giấy phép lần đầu của ngân hàng thương mại, chi nhánh ngân hàng nước ngoài, văn phòng đại diện nước ngoài | Điều 21 | CHUNK_173695_022]`
- **Allowed Roles:** `Admin,HR,Risk_Manager,Staff,Guest`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.229718`

#### Rank 3: Chunk `CHUNK_25692_065`
- **Document ID:** `25692`
- **Title:** Ngân hàng Nhà nước Việt Nam
- **Article:** `Điều 63`
- **Citation:** `[25692 | Ngân hàng Nhà nước Việt Nam | Điều 63 | CHUNK_25692_065]`
- **Allowed Roles:** `Admin,HR,Risk_Manager,Staff,Guest`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.226133`

#### Rank 4: Chunk `CHUNK_166269_099`
- **Document ID:** `166269`
- **Title:** Luật Hợp tác xã số 17/2023/QH15
- **Article:** `Điều 98`
- **Citation:** `[166269 | Luật Hợp tác xã số 17/2023/QH15 | Điều 98 | CHUNK_166269_099]`
- **Allowed Roles:** `Admin,HR,Risk_Manager,Staff,Guest`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.224392`

#### Rank 5: Chunk `CHUNK_166269_073`
- **Document ID:** `166269`
- **Title:** Luật Hợp tác xã số 17/2023/QH15
- **Article:** `Điều 72`
- **Citation:** `[166269 | Luật Hợp tác xã số 17/2023/QH15 | Điều 72 | CHUNK_166269_073]`
- **Allowed Roles:** `Admin,HR,Risk_Manager,Staff,Guest`
- **Access Decision:** `ALLOWED`
- **Rerank Score:** `0.206788`

---

## 4. Chứng minh 4 Yêu cầu Bắt buộc

1. **Role được phép nhận được chunk:** PASS — Cả 5 role (`Admin`, `HR`, `Risk_Manager`, `Staff`, `Guest`) đều nhận đúng các chunk tương ứng với quyền hạn của mình.
2. **Role không được phép KHÔNG nhận được chunk đó:** PASS — Role `Guest` bị loại bỏ 568 chunk vi phạm; `HR` bị loại 227 chunk không thuộc về HR; `Risk_Manager` bị loại 341 chunk không thuộc về Risk.
3. **Unauthorized chunk không xuất hiện trong context:** PASS — 100% các chunk trả về trong context của mọi role đều có vai trò tương ứng trong `allowed_roles`. Số chunk không có quyền xuất hiện trong context = 0.
4. **Citation/Document ID/Chunk ID không bị mất:** PASS — 100% các kết quả trả về đều lưu giữ nguyên vẹn `chunk_id`, `document_id`, `title`, `article` và chuỗi `citation` chuẩn hóa.

---

SECURE RETRIEVAL REUSE: PASS
NO UNAUTHORIZED CONTEXT: PASS
CITATION PRESERVED: PASS
