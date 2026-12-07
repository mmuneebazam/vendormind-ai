from odoo.tests.common import TransactionCase

class TestVendorQuote(TransactionCase):
    def setUp(self):
        super().setUp()
        self.vendor = self.env["res.partner"].create({"name":"Quote Supplier","supplier_rank":1})
        self.product = self.env["product.product"].create({"name":"Industrial Filter","purchase_ok":True})

    def test_quote_total_and_score(self):
        quote = self.env["vendormind.quote"].create({
            "name":"Offer A","partner_id":self.vendor.id,"product_id":self.product.id,
            "quantity":10,"unit_price":50,"lead_time_days":5,"quality_score":95
        })
        self.assertEqual(quote.total_price, 500)
        self.assertEqual(quote.overall_score, 95.5)
        self.assertEqual(quote.recommendation, "recommended")
