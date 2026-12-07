import json, logging, urllib.request, urllib.error
from odoo import models, _

_logger = logging.getLogger(__name__)

class VendorMindAIService(models.AbstractModel):
    _name = "vendormind.ai.service"
    _description = "VendorMind AI Insight Service"

    def build_assessment_payload(self, assessment):
        assessment.ensure_one()
        return {
            "vendor": assessment.partner_id.display_name,
            "risk_score": assessment.risk_score,
            "risk_level": assessment.risk_level,
            "risk_factors": assessment.risk_factors,
            "recommendation": assessment.recommendation,
            "metrics": {
                "payment_delay_days": assessment.payment_delay_days,
                "on_time_delivery_pct": assessment.on_time_delivery_pct,
                "quality_issue_rate": assessment.quality_issue_rate,
                "price_variance_pct": assessment.price_variance_pct,
                "compliance_valid": assessment.compliance_valid,
                "financial_stability": assessment.financial_stability
            }
        }

    def generate_explainable_summary(self, assessment):
        assessment.ensure_one()
        payload = self.build_assessment_payload(assessment)
        params = self.env["ir.config_parameter"].sudo()
        endpoint = params.get_param("vendormind_ai.endpoint")
        key = params.get_param("vendormind_ai.api_key")
        model = params.get_param("vendormind_ai.model", "gpt-4o-mini")
        if endpoint and key:
            body = {"model":model,"messages":[
                {"role":"system","content":"Summarize only supplied procurement evidence. Do not invent facts. Never approve a supplier."},
                {"role":"user","content":json.dumps(payload)}
            ],"temperature":0.1}
            req = urllib.request.Request(endpoint.rstrip("/")+"/chat/completions",
                data=json.dumps(body).encode(),
                headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"}, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=20) as response:
                    data = json.loads(response.read().decode())
                summary = data["choices"][0]["message"]["content"].strip()
                if summary:
                    return summary
            except (urllib.error.URLError, KeyError, ValueError, TimeoutError) as exc:
                _logger.warning("VendorMind AI endpoint failed; using rules fallback: %s", exc)
        return _("Rule-based assessment: %(level)s risk (%(score)s/100). Signals: %(factors)s. Recommendation: %(recommendation)s. Human procurement review is required.") % {
            "level":assessment.risk_level,"score":assessment.risk_score,
            "factors":assessment.risk_factors,"recommendation":assessment.recommendation
        }

    def action_generate_summary(self, assessment):
        summary = self.generate_explainable_summary(assessment)
        assessment.ai_summary = summary
        assessment.message_post(body=_("VendorMind summary generated. Human approval remains required."))
        return summary
