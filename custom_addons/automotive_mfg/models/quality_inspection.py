from odoo import _, api, fields, models
from odoo.exceptions import UserError

# Standard end-of-line (EOL) checklist used for every finished vehicle.
EOL_CHECKLIST = [
    ('body', 'Panel gaps & flushness within tolerance'),
    ('paint', 'Paint finish: no runs, orange peel or inclusions'),
    ('paint', 'Paint film thickness (target 90-120 µm)'),
    ('electrical', 'All lights, indicators and horn functional'),
    ('electrical', 'ECU diagnostics: no stored fault codes (OBD scan)'),
    ('powertrain', 'Engine / e-motor start and idle check'),
    ('powertrain', 'Fluid levels and leak test'),
    ('safety', 'Brake force on roller test bench'),
    ('safety', 'Airbag & seat-belt system check'),
    ('safety', 'Wheel alignment & headlamp aim'),
    ('water', 'Water-tightness test (monsoon booth)'),
    ('road', 'Road test: noise, vibration, harshness'),
]


class QualityInspection(models.Model):
    _name = 'automotive.quality.inspection'
    _description = 'Vehicle End-of-Line Quality Inspection'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

    name = fields.Char('Reference', default=lambda s: _('New'), readonly=True, copy=False)
    production_id = fields.Many2one('mrp.production', 'Manufacturing Order', index=True, tracking=True)
    product_id = fields.Many2one('product.product', 'Vehicle Model', required=True, tracking=True)
    lot_id = fields.Many2one('stock.lot', 'VIN', domain="[('product_id', '=', product_id)]", tracking=True)
    inspector_id = fields.Many2one('res.users', 'Inspector', default=lambda s: s.env.user, tracking=True)
    date = fields.Datetime(default=fields.Datetime.now, required=True)
    state = fields.Selection([
        ('draft', 'To Inspect'), ('in_progress', 'In Progress'),
        ('passed', 'Passed'), ('failed', 'Failed'),
    ], default='draft', required=True, tracking=True)
    line_ids = fields.One2many('automotive.quality.check.line', 'inspection_id', 'Checkpoints', copy=True)
    pass_rate = fields.Float('Pass Rate (%)', compute='_compute_stats', store=True)
    failed_count = fields.Integer('Failed Checks', compute='_compute_stats', store=True)
    notes = fields.Html('Notes')
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)

    @api.depends('line_ids.result')
    def _compute_stats(self):
        for rec in self:
            done = rec.line_ids.filtered(lambda l: l.result != 'pending')
            passed = done.filtered(lambda l: l.result == 'pass')
            rec.pass_rate = 100.0 * len(passed) / len(rec.line_ids) if rec.line_ids else 0.0
            rec.failed_count = len(done) - len(passed)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('automotive.quality.inspection') or _('New')
            if not vals.get('line_ids'):
                vals['line_ids'] = [(0, 0, {'sequence': i, 'category': c, 'name': n})
                                    for i, (c, n) in enumerate(EOL_CHECKLIST, 1)]
        return super().create(vals_list)

    @api.model
    def create_for_production(self, production):
        return self.create({
            'production_id': production.id,
            'product_id': production.product_id.id,
            'lot_id': production.lot_producing_id.id,
        })

    def action_start(self):
        self.write({'state': 'in_progress'})

    def action_pass_all(self):
        self.line_ids.filtered(lambda l: l.result == 'pending').write({'result': 'pass'})

    def action_validate(self):
        for rec in self:
            if rec.line_ids.filtered(lambda l: l.result == 'pending'):
                raise UserError(_('All checkpoints must be evaluated before validating %s.', rec.name))
            rec.state = 'failed' if rec.failed_count else 'passed'

    def action_reset(self):
        self.write({'state': 'draft'})


class QualityCheckLine(models.Model):
    _name = 'automotive.quality.check.line'
    _description = 'Quality Inspection Checkpoint'
    _order = 'sequence, id'

    inspection_id = fields.Many2one('automotive.quality.inspection', required=True, ondelete='cascade')
    sequence = fields.Integer(default=10)
    category = fields.Selection([
        ('body', 'Body'), ('paint', 'Paint'), ('electrical', 'Electrical'),
        ('powertrain', 'Powertrain'), ('safety', 'Safety'), ('water', 'Water Test'),
        ('road', 'Road Test'),
    ], required=True, default='body')
    name = fields.Char('Checkpoint', required=True)
    result = fields.Selection([('pending', 'Pending'), ('pass', 'Pass'), ('fail', 'Fail')],
                              default='pending', required=True)
    measurement = fields.Char()
    note = fields.Char()
