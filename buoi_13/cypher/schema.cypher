// Schema & Constraints for Wiki Risk Graph in Neo4j

// 1. Uniqueness Constraints on Node IDs
CREATE CONSTRAINT constraint_ruiro_id IF NOT EXISTS
FOR (r:RuiRo) REQUIRE r.id IS UNIQUE;

CREATE CONSTRAINT constraint_kiemsoat_id IF NOT EXISTS
FOR (k:KiemSoat) REQUIRE k.id IS UNIQUE;

CREATE CONSTRAINT constraint_sukienruiro_id IF NOT EXISTS
FOR (s:SuKienRuiRo) REQUIRE s.id IS UNIQUE;

// 2. Indexes for faster search
CREATE INDEX index_ruiro_name IF NOT EXISTS
FOR (r:RuiRo) ON (r.name);

CREATE INDEX index_kiemsoat_name IF NOT EXISTS
FOR (k:KiemSoat) ON (k.name);

CREATE INDEX index_sukien_risk_id IF NOT EXISTS
FOR (s:SuKienRuiRo) ON (s.risk_id);
