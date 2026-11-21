import json

from odoo import _, api, fields, models
from odoo.exceptions import AccessError


class IntegrationLog(models.Model):
    """Audit trail of every message exchanged with external systems and the cloud instance."""
    _name = 'automotive.integration.log'
    _description = 'Integration Log'
    _order = 'id desc'

    name = fields.Char('Reference', required=True)
    direction = fields.Selection([('inbound', 'Inbound'), ('outbound', 'Outbound')], required=True)
    channel = fields.Selection([
        ('hybrid_sync', 'Hybrid Sync (Plant <-> Cloud)'),
        ('dms', 'Dealer Management System (REST)'),
        ('edi', 'Supplier EDI'),
        ('bank', 'Bank'),
        ('bi', 'BI / Reporting'),
    ], required=True)
    record_type = fields.Char('Record Type')
    external_ref = fields.Char('External Reference', index=True)
    source_instance = fields.Char()
    payload = fields.Text()
    state = fields.Selection([('done', 'Processed'), ('error', 'Error')], default='done')
    company_id = fields.Many2one('res.company', default=lambda s: s.env.company)

    @api.model
    def log(self, direction, channel, record_type, ref, payload, source=None, state='done'):
        """Write an audit entry. Callable over RPC by integration users; returns the new id."""
        user = self.env.user
        if not (self.env.su or user.has_group('mrp.group_mrp_manager') or user.has_group('base.group_system')
                or user.has_group('sales_team.group_sale_salesman')):
            raise AccessError(_('Only integration / manager users may write integration logs.'))
        return self.sudo().create({
            'name': '%s %s' % (record_type, ref), 'direction': direction, 'channel': channel,
            'record_type': record_type, 'external_ref': ref, 'source_instance': source,
            'payload': json.dumps(payload, default=str, indent=2), 'state': state,
        }).id


class PlantStatus(models.Model):
    """Cloud-side replica of plant data pushed by the hybrid sync (one row per VIN)."""
    _name = 'automotive.plant.vehicle.status'
    _description = 'Plant Vehicle Status (synced from on-premise)'
    _order = 'vin'
    _rec_name = 'vin'

    vin = fields.Char('VIN', required=True, index=True)
    plant = fields.Char(required=True)
    model_code = fields.Char()
    model_name = fields.Char()
    built_on = fields.Datetime()
    quality_status = fields.Selection([
        ('draft', 'To Inspect'), ('in_progress', 'In Progress'), ('passed', 'Passed'), ('failed', 'Failed'),
    ])
    vehicle_status = fields.Char()
    last_sync = fields.Datetime()

    _sql_constraints = [('vin_plant_uniq', 'unique(vin, plant)', 'A VIN is synced once per plant.')]

    @api.model
    def upsert_from_plant(self, plant, rows):
        """Idempotent upsert called over XML-RPC by the plant sync job. Returns (created, updated)."""
        created = updated = 0
        now = fields.Datetime.now()
        for row in rows:
            vals = {
                'plant': plant, 'vin': row['vin'], 'model_code': row.get('model_code'),
                'model_name': row.get('model_name'), 'built_on': row.get('built_on') or False,
                'quality_status': row.get('quality_status') or False,
                'vehicle_status': row.get('vehicle_status'), 'last_sync': now,
            }
            rec = self.search([('vin', '=', row['vin']), ('plant', '=', plant)], limit=1)
            if rec:
                rec.write(vals)
                updated += 1
            else:
                self.create(vals)
                created += 1
        self.env['automotive.integration.log'].log(
            'inbound', 'hybrid_sync', 'vehicle_status_batch', '%s (%d rows)' % (plant, len(rows)),
            {'created': created, 'updated': updated}, source=plant)
        return [created, updated]
