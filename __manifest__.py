{
    "name": "VendorMind AI",
    "summary": "Explainable vendor risk scoring and procurement quotation comparison",
    "version": "19.0.1.0.0",
    "category": "Purchases",
    "author": "Muneeb Azam",
    "license": "LGPL-3",
    "depends": ["base", "purchase", "mail", "product"],
    "data": [
        "security/ir.model.access.csv",
        "data/sequence.xml",
        "views/vendor_assessment_views.xml",
        "views/vendor_quote_views.xml",
        "views/vendor_risk_event_views.xml",
        "views/vendor_menus.xml",
        "wizard/vendor_quote_compare_views.xml"
    ],
    "application": True,
    "installable": True
}