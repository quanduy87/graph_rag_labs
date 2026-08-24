# BÁO CÁO DỰNG MINI KNOWLEDGE GRAPH (KG BUILD REPORT)
**Buổi 14: Mini Knowledge Graph cho Bộ Quy Định Nội Bộ**
*Thời gian thực hiện: 2026-08-21*

---

## 1. TỔNG QUAN HỆ THỐNG THỰC THỂ VÀ QUAN HỆ

- **Thư mục dữ liệu nguồn**: `graph_rag_labs/buoi 10/kb+hops/` (Read-only)
- **Tập nhãn Node**:
  - `VanBan`: **15 nodes**
  - `DieuKhoan`: **792 nodes**
- **Tập loại Quan hệ (Relationships)**:
  - `CONTAINS` (`VanBan` -> `DieuKhoan`): **792 relations**
  - `SUA_DOI_BO_SUNG` (`VanBan` -> `VanBan`): **8 relations**
  - `NEXT` (`DieuKhoan` -> `DieuKhoan`): **777 relations**

---

## 2. QUY TẮC AN TOÀN DỮ LIỆU NEO4J (SAFETY GUARANTEES)
1. **Lọc dữ liệu thẻ**: Mọi Node và Relationship sinh ra trong buổi học đều được gắn nhãn `lab_session = "buoi_14"`.
2. **Không dùng Lệnh hủy hoại**: Tuyệt đối **không** dùng `MATCH (n) DETACH DELETE n` trên toàn bộ cơ sở dữ liệu.
3. **Thao tác An toàn**: Sử dụng lệnh `MERGE` kết hợp tham số khóa chính (`id`) để tránh tạo node trùng lặp.
