from odoo import api, fields, models

class ResPartner(models.Model):
    _inherit = "res.partner"

    vendormind_assessment_count = fields.Integer(compute="_compute_vendormind_metrics")
    vendormind_latest_score = fields.Float(compute="_compute_vendormind_metrics")
    vendormind_risk_level = fields.Selection(
        [("low","Low"),("medium","Medium"),("high","High"),("critical","Critical")],
        compute="_compute_vendormind_metrics"
    )

    def _compute_vendormind_metrics(self):
        Assessment = self.env["vendormind.assessment"]
        for partner in self:
            latest = Assessment.search(
                [("partner_id","=",partner.id),("state","=","done")],
                order="assessment_date desc,id desc", limit=1
            )
            partner.vendormind_assessment_count = Assessment.search_count([("partner_id","=",partner.id)])
            partner.vendormind_latest_score = latest.risk_score if latest else 0
            partner.vendormind_risk_level = latest.risk_level if latest else False

    def action_view_vendormind_assessments(self):
        self.ensure_one()
        return {"type":"ir.actions.act_window","name":"Vendor Assessments",
                "res_model":"vendormind.assessment","view_mode":"list,form",
                "domain":[("partner_id","=",self.id)],
                "context":{"default_partner_id":self.id}}
