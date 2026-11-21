from odoo import fields, models

FUNCTIONS = [
    ('production', 'Production'), ('quality', 'Quality'), ('inventory', 'Inventory'),
    ('sales', 'Sales'), ('finance', 'Finance'), ('marketing', 'Marketing'),
]


class ResCompany(models.Model):
    _inherit = 'res.company'

    auto_entity_role = fields.Selection([
        ('hq', 'Group Headquarters & Plant'),
        ('plant', 'Manufacturing Plant'),
        ('sales', 'Sales & Distribution Subsidiary'),
    ], string='Entity Role')
    auto_region = fields.Selection([
        ('emea', 'EMEA'), ('americas', 'Americas'), ('apac', 'Asia-Pacific'),
    ], string='Region')
    deployment_function_ids = fields.One2many('automotive.deployment.function', 'company_id',
                                              'Deployment Map')


class DeploymentFunction(models.Model):
    """Hybrid deployment map: which ERP function runs where, for each legal entity."""
    _name = 'automotive.deployment.function'
    _description = 'ERP Function Deployment (Hybrid)'
    _order = 'company_id, sequence'

    sequence = fields.Integer(default=10)
    company_id = fields.Many2one('res.company', required=True, ondelete='cascade')
    region = fields.Selection(related='company_id.auto_region', store=True)
    function = fields.Selection(FUNCTIONS, required=True)
    deployment = fields.Selection([
        ('on_premise', 'On-Premise (Plant Server)'),
        ('cloud', 'Cloud (Odoo.sh SaaS)'),
    ], required=True)
    system = fields.Char('Hosting Instance')
    odoo_apps = fields.Char('Odoo Apps / Modules')
    integration = fields.Selection([
        ('master', 'System of Record'),
        ('sync_up', 'Syncs Up to Cloud'),
        ('sync_down', 'Syncs Down to Plant'),
        ('bidirectional', 'Bi-directional Sync'),
    ], string='Data Flow')
    sync_frequency = fields.Char('Sync Frequency')
    rationale = fields.Text('Why Here')
