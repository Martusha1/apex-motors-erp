{
    'name': 'Automotive Manufacturing ERP',
    'version': '18.0.1.0.0',
    'summary': 'ERP setup for a car manufacturer: vehicle models, multi-level BOMs, '
               'production lines, VIN tracking and end-of-line quality inspections',
    'description': """
Automotive Manufacturing ERP (university project)
=================================================
* Vehicle / part master data with automotive attributes (segment, fuel type, power, OEM part no.)
* Multi-level BOMs: Body-in-White -> Painted Body -> Powertrain -> Finished Vehicle
* Production lines (work centers) with routings: Press Shop, Body Shop, Paint Shop,
  Powertrain Assembly, Final Assembly, End-of-Line Testing
* 17-character VIN generated automatically for every vehicle built
* End-of-line Quality Inspection checklist created for every finished vehicle
* Suppliers with vendor price lists and lead times, dealers as customers
* Finance: dealer invoices, supplier bills, payments, rolled-up vehicle cost & margin
* Marketing: CRM pipeline for dealer / fleet leads, launch campaigns, email marketing
* Re-ordering rules, maintenance equipment, and a demo dataset with real transactions

Global enterprise: three legal entities (EU HQ & plant, North America, Asia-Pacific),
multi-currency (EUR / USD / SGD), inter-company vehicle supply, and a hybrid deployment map
(plant functions on-premise, corporate functions in the cloud).

Workflows covered: Production, Quality, Finance, Sales, Inventory, Marketing.
""",
    'author': 'University Project Team',
    'category': 'Manufacturing',
    'license': 'LGPL-3',
    'depends': [
        # Production & Inventory
        'mrp', 'stock', 'mrp_account', 'maintenance', 'purchase_stock', 'purchase_mrp',
        # Sales
        'sale_management', 'sale_stock', 'sale_mrp',
        # Finance
        'account',
        # Marketing
        'crm', 'sale_crm', 'mass_mailing', 'mass_mailing_crm', 'mass_mailing_sale',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/sequences.xml',
        'views/quality_inspection_views.xml',
        'views/product_views.xml',
        'views/mrp_production_views.xml',
        'views/finance_views.xml',
        'views/enterprise_views.xml',
        'views/menus.xml',
        'views/integration_views.xml',
    ],
    'post_init_hook': 'post_init_hook',
    'application': True,
    'installable': True,
}
