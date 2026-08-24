// ============================================================
// DEMO QUERIES CHO WIKI RISK GRAPH TRÊN NEO4J
// ============================================================

// Query A: Xem toàn bộ Graph
MATCH (n)
OPTIONAL MATCH (n)-[r]->(m)
RETURN n, r, m;

// Query B: Tìm tất cả kiểm soát giảm thiểu cho rủi ro 'RR-001'
MATCH (k:KiemSoat)-[r:MITIGATES]->(r_node:RuiRo {id: 'RR-001'})
RETURN k.id AS ControlID, k.name AS ControlName, r.evidence_quote AS Evidence, r.verification_status AS Status;

// Query C: Tìm tất cả sự kiện rủi ro phát sinh từ rủi ro 'RR-001'
MATCH (r_node:RuiRo {id: 'RR-001'})-[r:OBSERVED_AS]->(s:SuKienRuiRo)
RETURN s.id AS EventID, s.occurred_at AS OccurredAt, s.severity AS Severity, s.loss_amount_vnd AS LossVND, s.description AS Description;

// Query D: Tìm đường đi đầy đủ 3 lớp: KiemSoat -> RuiRo -> SuKienRuiRo
MATCH path = (k:KiemSoat)-[:MITIGATES]->(r:RuiRo)-[:OBSERVED_AS]->(s:SuKienRuiRo)
RETURN path;

// Query E: Tìm các rủi ro CHƯA có kiểm soát giảm thiểu (Unmitigated Risks)
MATCH (r:RuiRo)
WHERE NOT ( (:KiemSoat)-[:MITIGATES]->(r) )
RETURN r.id AS RiskID, r.name AS RiskName, r.category AS Category, r.inherent_level AS InherentLevel;

// Query F: Tìm các quan hệ (Relation) chưa được xác minh (verification_status != 'VERIFIED')
MATCH (source)-[r]->(target)
WHERE r.verification_status <> 'VERIFIED'
RETURN source.id AS SourceID, type(r) AS RelationshipType, target.id AS TargetID, r.verification_status AS Status;
