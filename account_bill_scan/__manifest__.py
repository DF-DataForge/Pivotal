{
    "name": "Tickets scannen als leveranciersfactuur",
    "summary": "Kassatickets en facturen rechtstreeks met de camera scannen vanuit de Odoo-app",
    "description": """
Voegt een knop "Scan" toe aan de aankoopdagboeken op het boekhouddashboard en
aan de lijst met leveranciersfacturen. Op een telefoon of tablet opent de knop
meteen de camera. Eén of meerdere foto's worden samengevoegd tot één pdf en
ingelezen als conceptfactuur, net zoals bij de knop "Upload".
""",
    "category": "Accounting/Accounting",
    "version": "19.0.1.0.0",
    "author": "DataForge",
    "license": "LGPL-3",
    "depends": ["account"],
    "data": [
        "views/account_journal_dashboard_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "account_bill_scan/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
