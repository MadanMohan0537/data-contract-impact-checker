import unittest

from schemapact.contracts import QueryUsage, audit_lineage_evidence
from schemapact.fixtures import contract_v1


class LineageEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.contract=contract_v1()
        self.queries=[QueryUsage("risk-model","SELECT customer_id, amount FROM orders")]

    def test_current_complete_evidence_has_digest(self):
        report=audit_lineage_evidence(self.contract,self.queries,"2026-12-04T00:00:00Z","2026-12-05T00:00:00Z")
        self.assertTrue(report.complete)
        self.assertEqual("COMPLETE",report.verdict)
        self.assertEqual(24,report.evidence_age_hours)
        self.assertEqual(64,len(report.evidence_digest))

    def test_stale_evidence_cannot_claim_complete(self):
        report=audit_lineage_evidence(self.contract,self.queries,"2026-11-20T00:00:00Z","2026-12-05T00:00:00Z")
        self.assertTrue(report.lineage.complete)
        self.assertFalse(report.complete)
        self.assertEqual("STALE_EVIDENCE",report.verdict)

    def test_equivalent_order_and_format_have_stable_digest(self):
        first=[QueryUsage("risk-model","SELECT amount, customer_id FROM orders")]
        second=[QueryUsage("risk-model"," select  customer_id, amount from orders -- note")]
        a=audit_lineage_evidence(self.contract,first,"2026-12-04T00:00:00Z","2026-12-05T00:00:00Z")
        b=audit_lineage_evidence(self.contract,second,"2026-12-04T00:00:00Z","2026-12-05T00:00:00Z")
        self.assertEqual(a.evidence_digest,b.evidence_digest)

    def test_material_field_change_changes_digest(self):
        a=audit_lineage_evidence(self.contract,self.queries,"2026-12-04T00:00:00Z","2026-12-05T00:00:00Z")
        changed=[QueryUsage("risk-model","SELECT customer_id, amount, status FROM orders")]
        b=audit_lineage_evidence(self.contract,changed,"2026-12-04T00:00:00Z","2026-12-05T00:00:00Z")
        self.assertNotEqual(a.evidence_digest,b.evidence_digest)
        self.assertEqual("GAPS_FOUND",b.verdict)

    def test_age_boundary_is_current(self):
        report=audit_lineage_evidence(self.contract,self.queries,"2026-11-28T00:00:00Z","2026-12-05T00:00:00Z",168)
        self.assertTrue(report.evidence_current)

    def test_timestamps_are_validated(self):
        with self.assertRaises(ValueError): audit_lineage_evidence(self.contract,self.queries,"bad","2026-12-05T00:00:00Z")
        with self.assertRaises(ValueError): audit_lineage_evidence(self.contract,self.queries,"2026-12-04T00:00:00","2026-12-05T00:00:00Z")
        with self.assertRaises(ValueError): audit_lineage_evidence(self.contract,self.queries,"2026-12-06T00:00:00Z","2026-12-05T00:00:00Z")

    def test_recency_limit_is_validated(self):
        with self.assertRaises(ValueError): audit_lineage_evidence(self.contract,self.queries,"2026-12-04T00:00:00Z","2026-12-05T00:00:00Z",0)


if __name__ == "__main__":
    unittest.main()
