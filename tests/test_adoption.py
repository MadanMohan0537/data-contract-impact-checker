import unittest

from schemapact.contracts import ConsumerEvidence, score_contract_adoption
from schemapact.fixtures import contract_v1


class AdoptionScoreTests(unittest.TestCase):
    def setUp(self):
        self.contract=contract_v1()

    def test_all_declared_current_consumers_score_one(self):
        evidence=[ConsumerEvidence(consumer.name,"standard",12) for consumer in self.contract.consumers]
        report=score_contract_adoption(self.contract,evidence)
        self.assertEqual(1,report.raw_adoption)
        self.assertEqual(1,report.weighted_adoption)
        self.assertEqual((),report.priority_gaps)

    def test_critical_gap_outweighs_sandbox_gap(self):
        common=[ConsumerEvidence(consumer.name,"standard",12) for consumer in self.contract.consumers]
        critical=score_contract_adoption(self.contract,common+[ConsumerEvidence("executive-dashboard","critical",12)])
        sandbox=score_contract_adoption(self.contract,common+[ConsumerEvidence("sandbox-export","sandbox",12)])
        self.assertLess(critical.weighted_adoption,sandbox.weighted_adoption)

    def test_stale_declared_consumer_is_not_adopted(self):
        report=score_contract_adoption(self.contract,[ConsumerEvidence("risk-model","standard",169)])
        finding=report.findings[0]
        self.assertTrue(finding.declared)
        self.assertFalse(finding.evidence_current)
        self.assertEqual("stale_evidence",finding.gap_reason)

    def test_boundary_age_is_current(self):
        report=score_contract_adoption(self.contract,[ConsumerEvidence("risk-model","standard",168)])
        self.assertTrue(report.findings[0].adopted)

    def test_priority_gaps_rank_weight_then_name(self):
        report=score_contract_adoption(self.contract,[
          ConsumerEvidence("sandbox-export","sandbox",1),
          ConsumerEvidence("executive-dashboard","critical",1),
          ConsumerEvidence("risk-model","standard",200),
        ])
        self.assertEqual(("executive-dashboard","risk-model","sandbox-export"),report.priority_gaps)

    def test_report_exposes_exact_denominators(self):
        report=score_contract_adoption(self.contract,[
          ConsumerEvidence("revenue-dashboard","critical",1),
          ConsumerEvidence("sandbox-export","sandbox",1),
        ])
        self.assertEqual(2,report.consumers_known)
        self.assertEqual(1,report.consumers_adopted)
        self.assertEqual(5,report.adopted_weight)
        self.assertEqual(6,report.total_weight)
        self.assertAlmostEqual(5/6,report.weighted_adoption)

    def test_invalid_evidence_is_rejected(self):
        with self.assertRaises(ValueError): ConsumerEvidence("x","executive",1)
        with self.assertRaises(ValueError): ConsumerEvidence("x","standard",-1)
        with self.assertRaises(ValueError): score_contract_adoption(self.contract,[])
        with self.assertRaises(ValueError): score_contract_adoption(self.contract,[ConsumerEvidence("x","standard",1)],0)

    def test_duplicate_evidence_is_rejected(self):
        item=ConsumerEvidence("risk-model","standard",1)
        with self.assertRaises(ValueError): score_contract_adoption(self.contract,[item,item])


if __name__=="__main__": unittest.main()
