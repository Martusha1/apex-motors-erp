from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    auto_part_type = fields.Selection([
        ('vehicle', 'Finished Vehicle'),
        ('subassembly', 'Sub-assembly'),
        ('component', 'Purchased Component'),
        ('raw', 'Raw Material'),
    ], string='Automotive Item Type', index=True)
    auto_system = fields.Selection([
        ('body', 'Body & Structure'),
        ('paint', 'Paint & Coating'),
        ('powertrain', 'Powertrain'),
        ('chassis', 'Chassis & Suspension'),
        ('electrical', 'Electrical & Electronics'),
        ('interior', 'Interior'),
        ('exterior', 'Exterior & Glazing'),
        ('vehicle', 'Complete Vehicle'),
    ], string='Vehicle System')
    oem_part_number = fields.Char('OEM Part Number', index=True)
    vehicle_segment = fields.Selection([
        ('sedan', 'Sedan'), ('suv', 'SUV'), ('hatchback', 'Hatchback'),
        ('pickup', 'Pick-up'), ('van', 'Van'),
    ], string='Segment')
    fuel_type = fields.Selection([
        ('petrol', 'Petrol'), ('diesel', 'Diesel'), ('hybrid', 'Hybrid'),
        ('phev', 'Plug-in Hybrid'), ('ev', 'Battery Electric'),
    ], string='Fuel / Drive Type')
    engine_power_kw = fields.Integer('System Power (kW)')
    model_year = fields.Integer('Model Year')
    vin_count = fields.Integer('Vehicles Built', compute='_compute_vin_count')
    unit_margin = fields.Float('Unit Margin', compute='_compute_margin', digits='Product Price')
    margin_percent = fields.Float('Margin (%)', compute='_compute_margin')

    @api.depends('list_price', 'standard_price')
    def _compute_margin(self):
        for tmpl in self:
            tmpl.unit_margin = tmpl.list_price - tmpl.standard_price
            tmpl.margin_percent = 100.0 * tmpl.unit_margin / tmpl.list_price if tmpl.list_price else 0.0

    @api.depends('auto_part_type')
    def _compute_vin_count(self):
        Lot = self.env['stock.lot']
        for tmpl in self:
            tmpl.vin_count = Lot.search_count([('product_id.product_tmpl_id', '=', tmpl.id)]) \
                if tmpl.auto_part_type == 'vehicle' else 0

    def action_view_vins(self):
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id('automotive_mfg.action_vehicle_registry')
        action['domain'] = [('product_id.product_tmpl_id', '=', self.id)]
        return action
