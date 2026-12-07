from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

class VendorQuote(models.Model):
    _name = "vendormind.quote"
    _description = "Vendor Quotation Offer"
    _inherit = ["mail.thread","mail.activity.mixin"]
    _order = "overall_score desc,id"

    name = fields.Char(required=True, tracking=True)
    partner_id = fields.Many2one("res.partner", required=True, domain=[("supplier_rank",">",0)], tracking=True)
    product_id = fields.Many2one("product.product", required=True)
    quantity = fields.Float(default=1, required=True)
    unit_price = fields.Monetary(required=True, currency_field="currency_id")
    currency_id = fields.Many2one("res.currency", default=lambda self:self.env.company.currency_id, required=True)
    lead_time_days = fields.Integer(default=7)
    quality_score = fields.Float(default=80)
    valid_until = fields.Date()
    notes = fields.Text()
    total_price = fields.Monetary(compute="_compute_total", store=True, currency_field="currency_id")
    price_score = fields.Float(compute="_compute_score", store=True)
    delivery_score = fields.Float(compute="_compute_score", store=True)
    quality_component = fields.Float(compute="_compute_score", store=True)
    overall_score = fields.Float(compute="_compute_score", store=True, tracking=True)
    recommendation = fields.Selection(
        [("recommended","Recommended"),("consider","Consider"),("not_recommended","Not Recommended")],
        compute="_compute_score", store=True
    )
    assessment_id = fields.Many2one("vendormind.assessment")

    @api.depends("quantity","unit_price")
    def _compute_total(self):
        for rec in self:
            rec.total_price = rec.quantity * rec.unit_price

    @api.depends("unit_price","lead_time_days","quality_score","quantity","product_id")
    def _compute_score(self):
        for rec in self:
            peers = self.search([("product_id","=",rec.product_id.id),("quantity","=",rec.quantity)]) if rec.product_id else self
            lowest = min(peers.mapped("unit_price") or [rec.unit_price]) if rec.unit_price else 0
            rec.price_score = min(100, lowest / rec.unit_price * 100) if rec.unit_price else 0
            rec.delivery_score = max(0, 100 - rec.lead_time_days * 2)
            rec.quality_component = min(100, max(0, rec.quality_score))
            rec.overall_score = round(rec.price_score*.45 + rec.delivery_score*.25 + rec.quality_component*.30, 2)
            rec.recommendation = "recommended" if rec.overall_score >= 80 else "consider" if rec.overall_score >= 60 else "not_recommended"

    @api.constrains("quantity","unit_price","lead_time_days","quality_score")
    def _check_values(self):
        for rec in self:
            if rec.quantity <= 0 or rec.unit_price < 0 or rec.lead_time_days < 0:
                raise ValidationError(_("Quantity must be positive; price and lead time cannot be negative."))
            if not 0 <= rec.quality_score <= 100:
                raise ValidationError(_("Quality score must be between 0 and 100."))

    def action_open_compare(self):
        self.ensure_one()
        return {"type":"ir.actions.act_window","name":_("Compare Offers"),
                "res_model":"vendormind.quote.compare","view_mode":"form","target":"new",
                "context":{"default_product_id":self.product_id.id,"default_quantity":self.quantity}}
