#!/usr/bin/env python3
"""Hybrid deployment sync job: on-premise plant  <->  cloud ERP.

UP   (plant -> cloud): VIN registry with build date, quality status and vehicle status.
                       Upserted on the cloud into `automotive.plant.vehicle.status`.
DOWN (cloud -> plant): confirmed dealer orders for vehicles (demand signal for the plant),
                       written to the plant's Integration Log.

Uses only Odoo's standard XML-RPC API and the Python standard library, so it can run as a
cron job / systemd timer on the plant server. Authentication uses Odoo user API keys.

Usage:
    python3 plant_to_cloud_sync.py --config sync.ini            # one run
    python3 plant_to_cloud_sync.py --config sync.ini --dry-run  # show what would be sent
"""
import argparse
import configparser
import json
import logging
import sys
import xmlrpc.client

_logger = logging.getLogger('hybrid_sync')


class OdooClient:
    def __init__(self, url, db, login, api_key, name):
        self.url, self.db, self.name = url.rstrip('/'), db, name
        common = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/common', allow_none=True)
        self.uid = common.authenticate(db, login, api_key, {})
        if not self.uid:
            raise SystemExit(f'[{name}] authentication failed for {login} on {url} / {db}')
        self.api_key = api_key
        self.models = xmlrpc.client.ServerProxy(f'{self.url}/xmlrpc/2/object', allow_none=True)

    def call(self, model, method, *args, **kwargs):
        return self.models.execute_kw(self.db, self.uid, self.api_key, model, method, list(args), kwargs)


def collect_plant_vehicles(plant):
    """Read VINs, quality inspections and deliveries from the plant instance."""
    lots = plant.call('stock.lot', 'search_read', [('product_id.auto_part_type', '=', 'vehicle')],
                      fields=['name', 'product_id'])
    inspections = plant.call('automotive.quality.inspection', 'search_read',
                             [('lot_id', 'in', [l['id'] for l in lots])], fields=['lot_id', 'state'])
    quality = {i['lot_id'][0]: i['state'] for i in inspections}
    mos = plant.call('mrp.production', 'search_read',
                     [('lot_producing_id', 'in', [l['id'] for l in lots]), ('state', '=', 'done')],
                     fields=['lot_producing_id', 'date_finished'])
    built = {m['lot_producing_id'][0]: m['date_finished'] for m in mos}
    delivered = {ml['lot_id'][0] for ml in plant.call(
        'stock.move.line', 'search_read',
        [('lot_id', 'in', [l['id'] for l in lots]), ('state', '=', 'done'),
         ('location_dest_id.usage', '=', 'customer')], fields=['lot_id'])}
    products = {p['id']: p for p in plant.call(
        'product.product', 'read', list({l['product_id'][0] for l in lots}), fields=['default_code', 'name'])}
    rows = []
    for lot in lots:
        q = quality.get(lot['id'])
        status = ('delivered' if lot['id'] in delivered else 'released' if q == 'passed'
                  else 'quality_hold' if q == 'failed' else 'awaiting_inspection')
        product = products[lot['product_id'][0]]
        rows.append({'vin': lot['name'], 'model_code': product['default_code'], 'model_name': product['name'],
                     'built_on': built.get(lot['id']), 'quality_status': q, 'vehicle_status': status})
    return rows


def collect_cloud_demand(cloud):
    """Read confirmed dealer order lines for vehicles from the cloud instance."""
    lines = cloud.call('sale.order.line', 'search_read',
                       [('order_id.state', '=', 'sale'), ('product_id.auto_part_type', '=', 'vehicle')],
                       fields=['order_id', 'order_partner_id', 'product_id', 'product_uom_qty', 'qty_delivered'])
    return [{'order': l['order_id'][1], 'dealer': l['order_partner_id'][1], 'model': l['product_id'][1],
             'ordered': l['product_uom_qty'], 'delivered': l['qty_delivered'],
             'open_qty': l['product_uom_qty'] - l['qty_delivered']} for l in lines]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--config', required=True, help='INI file with [plant] and [cloud] sections')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')

    cfg = configparser.ConfigParser()
    if not cfg.read(args.config):
        raise SystemExit(f'Cannot read config {args.config}')
    plant_name = cfg['plant'].get('plant_name', 'PLANT')
    plant = OdooClient(cfg['plant']['url'], cfg['plant']['db'], cfg['plant']['login'], cfg['plant']['api_key'], 'plant')
    cloud = OdooClient(cfg['cloud']['url'], cfg['cloud']['db'], cfg['cloud']['login'], cfg['cloud']['api_key'], 'cloud')

    # UP: plant -> cloud
    rows = collect_plant_vehicles(plant)
    _logger.info('UP: %d vehicles read from plant %s', len(rows), plant_name)
    if args.dry_run:
        print(json.dumps(rows, indent=2, default=str))
    else:
        created, updated = cloud.call('automotive.plant.vehicle.status', 'upsert_from_plant', plant_name, rows)
        _logger.info('UP: cloud upsert done - %d created, %d updated', created, updated)

    # DOWN: cloud -> plant
    demand = collect_cloud_demand(cloud)
    open_lines = [d for d in demand if d['open_qty'] > 0]
    _logger.info('DOWN: %d open dealer order lines read from cloud', len(open_lines))
    if args.dry_run:
        print(json.dumps(open_lines, indent=2))
    else:
        plant.call('automotive.integration.log', 'log', 'inbound', 'hybrid_sync', 'dealer_demand',
                   'cloud (%d open lines)' % len(open_lines), open_lines, source=cloud.url)
    return 0


if __name__ == '__main__':
    sys.exit(main())
