// =========================================================
// DEMO QUERIES CYPHER - BUỔI 14 MINI KNOWLEDGE GRAPH
// =========================================================

// Query A — Xem graph Buổi 14
MATCH (n {lab_session: "buoi_14"})-[r]->(m {lab_session: "buoi_14"})
RETURN n, r, m
LIMIT 100;

// Query B — Từ văn bản tới điều khoản
MATCH (v:VanBan {lab_session: "buoi_14"})-[:CONTAINS]->(d:DieuKhoan)
RETURN v, d
LIMIT 50;

// Query C — Xem chuỗi điều khoản kế tiếp (NEXT)
MATCH (d1:DieuKhoan {lab_session: "buoi_14"})-[:NEXT]->(d2:DieuKhoan {lab_session: "buoi_14"})
RETURN d1.id, d1.article, d2.id, d2.article
LIMIT 30;

// Query D — Quan hệ văn bản có trong dữ liệu (THAM_CHIEU / SUA_DOI_BO_SUNG)
MATCH (v1:VanBan {lab_session: "buoi_14"})-[r]->(v2:VanBan {lab_session: "buoi_14"})
WHERE type(r) <> "CONTAINS"
RETURN v1.so_ky_hieu, type(r), v2.so_ky_hieu
LIMIT 20;

// Query E — Tìm node không có liên kết (Orphan Nodes)
MATCH (n {lab_session: "buoi_14"})
WHERE NOT (n)--()
RETURN count(n) AS orphan_count;
