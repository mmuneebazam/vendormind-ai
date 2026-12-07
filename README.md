# VendorMind AI — Odoo 19

Explainable vendor risk scoring and procurement quotation comparison.

VendorMind AI helps procurement teams structure supplier risk signals, compare vendor offers and document a transparent recommendation. It is decision support only: it does not approve suppliers, create purchase orders or replace procurement review.

## Features
- Supplier risk assessment with deterministic, explainable scoring.
- Low / Medium / High / Critical risk bands.
- Risk-event register for compliance, delivery and quality signals.
- Vendor quotation records with weighted offer comparison.
- Score weights: price 45%, delivery 25%, quality 30%.
- Optional OpenAI-compatible narrative service with deterministic fallback.
- Chatter tracking on assessments and quotations.
- Human decision remains mandatory.

## Architecture
```text
Odoo 19 UI
 ├─ Vendor Assessments → vendormind.assessment
 │   ├─ Explainable risk formula
 │   ├─ vendormind.risk.event
 │   └─ vendormind.ai.service (optional external LLM)
 ├─ Quotation Offers → vendormind.quote
 └─ Compare Offers → vendormind.quote.compare (TransientModel)
```

## Risk model
| Signal | Trigger | Points |
|---|---|---:|
| Payment delay | >30 days / >10 days | 25 / 12 |
| On-time delivery | <70% / <90% | 25 / 12 |
| Quality issue rate | >10% / >3% | 20 / 10 |
| Price variance | >20% / >10% | 15 / 7 |
| Compliance | Invalid / expired | 25 |
| Financial stability | Weak / stable | 15 / 5 |

Score is capped at 100. Bands: Low 0–24, Medium 25–49, High 50–74, Critical 75–100. These are illustrative starting weights; calibrate with procurement owners and historical supplier data before production use.

## Install on local Windows Odoo 19
1. Extract this addon to `D:\odoo19\custom_addons\vendormind_ai`.
2. Ensure `D:/odoo19/custom_addons` is included in `addons_path` in `D:\odoo19\odoo.conf`.
3. Restart Odoo and update the Apps List.
4. Install **VendorMind AI**.

PowerShell:
```powershell
cd D:\odoo19
.\.venv\Scripts\Activate.ps1
python .\odoo\odoo-bin -c .\odoo.conf -d YOUR_TEST_DB -i vendormind_ai --stop-after-init
```
Then start Odoo and visit `http://localhost:8019`.

## Optional AI configuration
System parameters (Settings → Technical → Parameters → System Parameters):
- `vendormind_ai.endpoint`: OpenAI-compatible API base URL, e.g. `https://api.openai.com/v1`
- `vendormind_ai.api_key`: secret key; never commit it.
- `vendormind_ai.model`: model identifier.

The AI service sends assessment fields only. Review privacy, vendor confidentiality and provider terms before enabling it. The deterministic score remains authoritative. The AI service is a backend service method; wire it to a controlled UI action and suitable group access before enabling it for users.

## Tests
```powershell
python .\odoo\odoo-bin -c .\odoo.conf -d vendormind_test -i vendormind_ai --test-enable --stop-after-init
```
Tests cover low/critical risk, state transition, quote totals and weighted score. Run against a disposable database.

## Known MVP limitations
- Quote records are standalone and do not yet import native `purchase.order` / RFQ lines.
- Price comparison assumes matching product, exact quantity and comparable currency. Add currency conversion before multi-currency deployment.
- Dedicated procurement groups, record rules and multi-company isolation are required before production.
- The expired-quote workflow and native purchase-history ingestion are future milestones.
- Validate Odoo 19 installation in your own environment before using with live data.

## License
LGPL-3.
