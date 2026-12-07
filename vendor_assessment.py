from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

class VendorAssessment(models.Model):
    _name = "vendormind.assessment"
    _description = "Vendor Risk Assessment"
    _inherit = ["mail.thread","mail.activity.mixin"]
    _order = "assessment_date desc,id desc"

    name = fields.Char(default="New", required=True, copy=False, readonly=True)
    partner_id = fields.Many2one("res.partner", required=True, index=True, tracking=True,
                                 domain=[("supplier_rank",">",0)])
    assessment_date = fields.Date(default=fields.Date.context_today, required=True)
    state = fields.Selection([("draft","Draft"),("done","Assessed"),("cancel","Cancelled")],
                             default="draft", tracking=True, required=True)
    payment_delay_days = fields.Float()
    on_time_delivery_pct = fields.Float(default=100)
    quality_issue_rate = fields.Float()
    price_variance_pct = fields.Float()
    compliance_valid = fields.Boolean(default=True)
    financial_stability = fields.Selection(
        [("strong","Strong"),("stable","Stable"),("weak","Weak")],
        default="stable", required=True
    )
    risk_score = fields.Float(compute="_compute_risk", store=True, tracking=True)
    risk_level = fields.Selection(
        [("low","Low"),("medium","Medium"),("high","High"),("critical","Critical")],
        compute="_compute_risk", store=True, tracking=True
    )
    risk_factors = fields.Text(compute="_compute_risk", store=True)
    recommendation = fields.Text(compute="_compute_risk", store=True)
    ai_summary = fields.Text(readonly=True)
    event_ids = fields.One2many("vendormind.risk.event","assessment_id")

    @api.depends("payment_delay_days","on_time_delivery_pct","quality_issue_rate",
                 "price_variance_pct","compliance_valid","financial_stability")
    def _compute_risk(self):
        for rec in self:
            score, factors = 0, []
            if rec.payment_delay_days > 30:
                score += 25; factors.append("Payment delay >30 days (+25)")
            elif rec.payment_delay_days > 10:
                score += 12; factors.append("Payment delay >10 days (+12)")
            if rec.on_time_delivery_pct < 70:
                score += 25; factors.append("On-time delivery <70% (+25)")
            elif rec.on_time_delivery_pct < 90:
                score += 12; factors.append("On-time delivery <90% (+12)")
            if rec.quality_issue_rate > 10:
                score += 20; factors.append("Quality issue rate >10% (+20)")
            elif rec.quality_issue_rate > 3:
                score += 10; factors.append("Quality issue rate >3% (+10)")
            if rec.price_variance_pct > 20:
                score += 15; factors.append("Price variance >20% (+15)")
            elif rec.price_variance_pct > 10:
                score += 7; factors.append("Price variance >10% (+7)")
            if not rec.compliance_valid:
                score += 25; factors.append("Compliance invalid/expired (+25)")
            if rec.financial_stability == "weak":
                score += 15; factors.append("Weak financial stability (+15)")
            elif rec.financial_stability == "stable":
                score += 5; factors.append("Stable financial status (+5)")
            score = min(score, 100)
            rec.risk_score = score
            rec.risk_level = "critical" if score >= 75 else "high" if score >= 50 else "medium" if score >= 25 else "low"
            rec.risk_factors = "\n".join(factors) or "No configured risk signals detected."
            rec.recommendation = (
                "Management review required; do not onboard automatically." if score >= 75 else
                "Procurement manager approval and mitigation plan required." if score >= 50 else
                "Proceed with additional monitoring." if score >= 25 else
                "Suitable for standard procurement review."
            )

    @api.constrains("on_time_delivery_pct","quality_issue_rate","price_variance_pct","payment_delay_days")
    def _check_metrics(self):
        for rec in self:
            if not 0 <= rec.on_time_delivery_pct <= 100:
                raise ValidationError(_("On-time delivery must be between 0 and 100."))
            if min(rec.quality_issue_rate,rec.price_variance_pct,rec.payment_delay_days) < 0:
                raise ValidationError(_("Risk metrics cannot be negative."))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name","New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code("vendormind.assessment") or "New"
        return super().create(vals_list)

    def action_assess(self):
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Only draft assessments can be assessed."))
            rec.state = "done"
            rec.message_post(body=_("Assessment completed using explainable scoring rules."))
        return True

    def action_reset_to_draft(self):
        self.write({"state":"draft"})
        return True
