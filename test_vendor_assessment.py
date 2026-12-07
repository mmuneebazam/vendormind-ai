from odoo.tests.common import TransactionCase

class TestVendorAssessment(TransactionCase):
    def setUp(self):
        super().setUp()
        self.vendor = self.env["res.partner"].create({"name":"Test Supplier","supplier_rank":1})

    def test_low_risk(self):
        assessment = self.env["vendormind.assessment"].create({
            "partner_id":self.vendor.id,"payment_delay_days":0,"on_time_delivery_pct":98,
            "quality_issue_rate":1,"price_variance_pct":2,"compliance_valid":True,
            "financial_stability":"strong"
        })
        self.assertEqual(assessment.risk_score, 0)
        self.assertEqual(assessment.risk_level, "low")

    def test_critical_risk(self):
        assessment = self.env["vendormind.assessment"].create({
            "partner_id":self.vendor.id,"payment_delay_days":45,"on_time_delivery_pct":60,
            "quality_issue_rate":15,"price_variance_pct":25,"compliance_valid":False,
            "financial_stability":"weak"
        })
        self.assertEqual(assessment.risk_score, 100)
        self.assertEqual(assessment.risk_level, "critical")

    def test_assessment_state(self):
        assessment = self.env["vendormind.assessment"].create({"partner_id":self.vendor.id})
        assessment.action_assess()
        self.assertEqual(assessment.state, "done")
