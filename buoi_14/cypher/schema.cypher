// =========================================================
// SCHEMA CYPHER - BUỔI 14 MINI KNOWLEDGE GRAPH
// =========================================================

// 1. Constraints for Unique IDs
CREATE CONSTRAINT vanban_id_unique IF NOT EXISTS
FOR (v:VanBan) REQUIRE v.id IS UNIQUE;

CREATE CONSTRAINT dieukhoan_id_unique IF NOT EXISTS
FOR (d:DieuKhoan) REQUIRE d.id IS UNIQUE;

// 2. Indexes for fast retrieval
CREATE INDEX vanban_so_ky_hieu_idx IF NOT EXISTS
FOR (v:VanBan) ON (v.so_ky_hieu);

CREATE INDEX dieukhoan_doc_id_idx IF NOT EXISTS
FOR (d:DieuKhoan) ON (d.document_id);
