from odoo import fields, models


class MrpProduction(models.Model):
    _inherit = 'mrp.production'

    inspection_ids = fields.One2many('automotive.quality.inspection', 'production_id', 'Quality Inspections')
    inspection_count = fields.Integer(compute='_compute_inspection_count')
    is_vehicle = fields.Boolean(compute='_compute_is_vehicle')

    def _compute_inspection_count(self):
        for mo in self:
            mo.inspection_count = len(mo.inspection_ids)

    def _compute_is_vehicle(self):
        for mo in self:
            mo.is_vehicle = mo.product_id.auto_part_type == 'vehicle'

    def _prepare_stock_lot_values(self):
        """Vehicles get a 17-character VIN instead of a generic serial number."""
        vals = super()._prepare_stock_lot_values()
        if self.product_id.auto_part_type == 'vehicle':
            vals['name'] = self.env['ir.sequence'].next_by_code('automotive.vin')
        return vals

    def button_mark_done(self):
        res = super().button_mark_done()
        for mo in self.filtered(lambda m: m.state == 'done' and m.is_vehicle and not m.inspection_ids):
            self.env['automotive.quality.inspection'].create_for_production(mo)
        return res

    def action_view_inspections(self):
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id('automotive_mfg.action_quality_inspection')
        action['domain'] = [('production_id', '=', self.id)]
        action['context'] = {'default_production_id': self.id}
        if len(self.inspection_ids) == 1:
            action.update(view_mode='form', res_id=self.inspection_ids.id,
                          views=[(False, 'form')])
        return action
