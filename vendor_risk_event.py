from odoo import fields, models

class VendorRiskEvent(models.Model):
    _name = "vendormind.risk.event"
    _description = "Vendor Risk Signal"
    _order = "event_date desc,id desc"
    name = fields.Char(required=True)
    partner_id = fields.Many2one("res.partner", required=True, index=True)
    assessment_id = fields.Many2one("vendormind.assessment", ondelete="cascade")
    event_date = fields.Date(default=fields.Date.context_today, required=True)
    severity = fields.Selection([("info","Info"),("warning","Warning"),("high","High"),("critical","Critical")], default="warning", required=True)
    source = fields.Selection([("manual","Manual"),("purchase","Purchase History"),("compliance","Compliance"),("system","System")], default="manual", required=True)
    description = fields.Text()
    resolved = fields.Boolean(default=False)
