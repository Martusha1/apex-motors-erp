"""REST API for external systems (dealer management systems, logistics partners, BI).

Authentication: standard Odoo user API keys sent as a bearer token
    Authorization: Bearer <api-key>
(Preferences -> Account Security -> New API Key).
"""
import json

from odoo import http
from odoo.http import request

API = '/api/v1/automotive'


def _json(data, status=200):
    return request.make_response(json.dumps(data, default=str, indent=2), status=status,
                                 headers=[('Content-Type', 'application/json')])


def _vehicle_payload(lot):
    env = request.env
    insp = env['automotive.quality.inspection'].search([('lot_id', '=', lot.id)], limit=1)
    mo = env['mrp.production'].search([('lot_producing_id', '=', lot.id)], limit=1)
    delivery = env['stock.move.line'].search([
        ('lot_id', '=', lot.id), ('state', '=', 'done'), ('location_dest_id.usage', '=', 'customer'),
    ], limit=1)
    product = lot.product_id
    return {
        'vin': lot.name,
        'model': product.name,
        'model_code': product.default_code,
        'fuel_type': product.fuel_type,
        'model_year': product.model_year,
        'built_on': mo.date_finished,
        'manufacturing_order': mo.name,
        'quality': {'reference': insp.name, 'status': insp.state, 'pass_rate': insp.pass_rate} if insp else None,
        'status': ('delivered' if delivery else
                   'released' if insp.state == 'passed' else
                   'quality_hold' if insp.state == 'failed' else 'awaiting_inspection'),
        'delivered_to': delivery.picking_id.partner_id.name if delivery else None,
    }


class AutomotiveApi(http.Controller):

    @http.route(f'{API}/vehicles', type='http', auth='bearer', methods=['GET'], csrf=False)
    def vehicles(self, status=None, **kw):
        """List built vehicles (VIN registry), optionally filtered by status."""
        lots = request.env['stock.lot'].search([('product_id.auto_part_type', '=', 'vehicle')], order='name')
        data = [_vehicle_payload(lot) for lot in lots]
        if status:
            data = [v for v in data if v['status'] == status]
        return _json({'count': len(data), 'vehicles': data})

    @http.route(f'{API}/vehicles/<string:vin>', type='http', auth='bearer', methods=['GET'], csrf=False)
    def vehicle(self, vin, **kw):
        """Track one vehicle by VIN: production, quality and delivery status."""
        lot = request.env['stock.lot'].search([('name', '=', vin), ('product_id.auto_part_type', '=', 'vehicle')],
                                              limit=1)
        if not lot:
            return _json({'error': 'VIN not found', 'vin': vin}, status=404)
        return _json(_vehicle_payload(lot))

    @http.route(f'{API}/models', type='http', auth='bearer', methods=['GET'], csrf=False)
    def models(self, **kw):
        """Vehicle catalogue with dealer price and available (quality-released) stock."""
        products = request.env['product.product'].search([('auto_part_type', '=', 'vehicle')])
        return _json([{
            'code': p.default_code, 'name': p.name, 'segment': p.vehicle_segment, 'fuel_type': p.fuel_type,
            'power_kw': p.engine_power_kw, 'model_year': p.model_year, 'dealer_price': p.list_price,
            'currency': request.env.company.currency_id.name, 'on_hand': p.qty_available,
        } for p in products])

    @http.route(f'{API}/dealer-orders', type='http', auth='bearer', methods=['POST'], csrf=False)
    def create_dealer_order(self, **kw):
        """Create a quotation from a dealer management system.

        Body: {"dealer": "City Motors Dealership", "reference": "DMS-123",
               "lines": [{"model_code": "VH-S1-PET", "quantity": 2}]}
        """
        try:
            body = json.loads(request.httprequest.get_data() or b'{}')
        except ValueError:
            return _json({'error': 'Invalid JSON body'}, status=400)
        env = request.env
        dealer = env['res.partner'].search([('name', '=', body.get('dealer')), ('customer_rank', '>', 0)], limit=1)
        if not dealer:
            return _json({'error': 'Unknown dealer', 'dealer': body.get('dealer')}, status=422)
        lines = []
        for line in body.get('lines') or []:
            product = env['product.product'].search([('default_code', '=', line.get('model_code')),
                                                     ('auto_part_type', '=', 'vehicle')], limit=1)
            qty = line.get('quantity') or 0
            if not product or not isinstance(qty, (int, float)) or qty <= 0:
                return _json({'error': 'Invalid line', 'line': line}, status=422)
            lines.append((0, 0, {'product_id': product.id, 'product_uom_qty': qty}))
        if not lines:
            return _json({'error': 'At least one line is required'}, status=422)
        order = env['sale.order'].create({
            'partner_id': dealer.id, 'client_order_ref': body.get('reference'), 'order_line': lines,
        })
        env['automotive.integration.log'].log('inbound', 'dms', 'dealer_order', order.name, body)
        return _json({'order': order.name, 'state': order.state, 'amount_total': order.amount_total,
                      'currency': order.currency_id.name}, status=201)
