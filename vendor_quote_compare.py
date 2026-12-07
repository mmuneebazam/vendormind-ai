from odoo import api, fields, models, _

class VendorQuoteCompare(models.TransientModel):
    _name = "vendormind.quote.compare"
    _description = "Compare Vendor Quotations"
    product_id = fields.Many2one("product.product", required=True)
    quantity = fields.Float(default=1, required=True)
    quote_ids = fields.Many2many("vendormind.quote", compute="_compute_quotes")
    best_quote_id = fields.Many2one("vendormind.quote", compute="_compute_best")
    explanation = fields.Text(compute="_compute_best")

    @api.depends("product_id","quantity")
    def _compute_quotes(self):
        for rec in self:
            rec.quote_ids = self.env["vendormind.quote"].search([
                ("product_id","=",rec.product_id.id),("quantity","=",rec.quantity)
            ]) if rec.product_id else False

    @api.depends("quote_ids","quote_ids.overall_score")
    def _compute_best(self):
        for rec in self:
            best = rec.quote_ids.sorted(key=lambda q:q.overall_score, reverse=True)[:1]
            rec.best_quote_id = best
            rec.explanation = (_("Top weighted score: %s/100. Price 45%%, delivery 25%%, quality 30%%. Review vendor risk and terms before selection.") % best.overall_score) if best else _("No matching quotations.")
