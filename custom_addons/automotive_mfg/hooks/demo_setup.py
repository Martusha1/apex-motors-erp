"""Demo dataset for the Automotive Manufacturing ERP.

Runs once when the module is installed and walks every workflow end to end:
Inventory -> Production -> Quality -> Sales -> Finance, plus Marketing.
All company, supplier and customer names are fictional.
"""
import logging
from datetime import timedelta

from odoo import fields

_logger = logging.getLogger(__name__)

WORKCENTERS = [
    # code, name, cost per hour, parallel capacity
    ('PRESS', 'Press Shop (Stamping)', 180.0, 1),
    ('BODY', 'Body Shop (Robotic Welding)', 150.0, 2),
    ('PAINT', 'Paint Shop', 140.0, 2),
    ('PWT', 'Powertrain Assembly', 95.0, 2),
    ('FINAL', 'Final Assembly Line', 85.0, 3),
    ('EOL', 'End-of-Line Testing', 110.0, 1),
]

SUPPLIERS = [
    ('steel', 'Nordic Steel AB', 'se'),
    ('weld', 'WeldTech Supplies', 'de'),
    ('paint', 'ColorCoat Paints', 'de'),
    ('pwt', 'Precision Powertrain Ltd', 'uk'),
    ('volt', 'VoltCell Energy', 'kr'),
    ('elec', 'ElectroWire Systems', 'ro'),
    ('glass', 'ClearView Glass & Lighting', 'cz'),
    ('tyre', 'RoadGrip Tyres', 'it'),
    ('brake', 'SafeStop Braking', 'de'),
    ('seat', 'ComfortSeat Interiors', 'pl'),
]

CUSTOMERS = [
    ('city', 'City Motors Dealership', 'bg', 'sales@citymotors.example'),
    ('highway', 'Highway Auto Group', 'ro', 'orders@highwayauto.example'),
    ('fleet', 'Fleet Rent Co.', 'gr', 'procurement@fleetrent.example'),
    ('green', 'Green Mobility Leasing', 'at', 'fleet@greenmobility.example'),
]

# key, code, name, type, system, uom, cost, supplier, lead days, initial stock
PURCHASED = [
    ('steel', 'RM-STL-001', 'Galvanised Steel Coil', 'raw', 'body', 'kg', 2.09, 'steel', 14, 6000),
    ('alu', 'RM-ALU-002', 'Aluminium Closure Panel', 'raw', 'body', 'unit', 161.50, 'steel', 14, 60),
    ('weld', 'RM-WLD-003', 'Spot-Weld Consumables Kit', 'raw', 'body', 'unit', 76.00, 'weld', 5, 20),
    ('primer', 'RM-PRM-004', 'E-Coat Primer', 'raw', 'paint', 'litre', 18.05, 'paint', 7, 150),
    ('basecoat', 'RM-PNT-005', 'Basecoat Paint (Apex Blue)', 'raw', 'paint', 'litre', 41.80, 'paint', 7, 200),
    ('clear', 'RM-CLR-006', 'Clear Coat', 'raw', 'paint', 'litre', 28.50, 'paint', 7, 100),
    ('engine', 'PT-ENG-101', '1.5L Turbo Petrol Engine', 'component', 'powertrain', 'unit', 4560.00, 'pwt', 21, 12),
    ('at6', 'PT-TRN-102', '6-Speed Automatic Transmission', 'component', 'powertrain', 'unit', 2565.00, 'pwt', 21, 8),
    ('ecvt', 'PT-TRN-103', 'e-CVT Hybrid Transmission', 'component', 'powertrain', 'unit', 3040.00, 'pwt', 21, 5),
    ('motor', 'PT-MOT-104', '60 kW Traction e-Motor', 'component', 'powertrain', 'unit', 3610.00, 'volt', 30, 4),
    ('battery', 'PT-BAT-105', '1.8 kWh HV Battery Pack', 'component', 'electrical', 'unit', 3990.00, 'volt', 30, 4),
    ('exhaust', 'PT-EXH-106', 'Exhaust System with Catalytic Converter', 'component', 'powertrain', 'unit', 722.00, 'pwt', 10, 12),
    ('ecu', 'EL-ECU-201', 'Engine Control Unit (ECU)', 'component', 'electrical', 'unit', 551.00, 'elec', 10, 15),
    ('harness', 'EL-HAR-202', 'Main Wiring Harness', 'component', 'electrical', 'unit', 855.00, 'elec', 10, 12),
    ('headlight', 'EL-HDL-203', 'LED Headlight Pair', 'component', 'electrical', 'unit', 988.00, 'glass', 12, 12),
    ('wheel17', 'CH-WHL-301', '17" Alloy Wheel & Tyre', 'component', 'chassis', 'unit', 266.00, 'tyre', 7, 32),
    ('wheel19', 'CH-WHL-302', '19" Alloy Wheel & Tyre', 'component', 'chassis', 'unit', 399.00, 'tyre', 7, 16),
    ('brake', 'CH-BRK-303', 'Brake System Kit (ABS/ESC)', 'component', 'chassis', 'unit', 1159.00, 'brake', 10, 12),
    ('susp', 'CH-SUS-304', 'Suspension Kit', 'component', 'chassis', 'unit', 1368.00, 'brake', 10, 12),
    ('seats', 'IN-SEA-401', 'Seat Set (5 Seats)', 'component', 'interior', 'unit', 2185.00, 'seat', 14, 12),
    ('dash', 'IN-DSH-402', 'Dashboard & Infotainment Module', 'component', 'interior', 'unit', 1862.00, 'seat', 14, 12),
    ('glass', 'EX-WSH-501', 'Windshield & Glazing Set', 'component', 'exterior', 'unit', 646.00, 'glass', 12, 12),
]

# key, code, name, type, system, extra vals, components [(key, qty)], operations [(name, wc, minutes)]
MANUFACTURED = [
    ('biw_s1', 'SA-BIW-S1', 'Body-in-White - Sedan S1', 'subassembly', 'body', {},
     [('steel', 320), ('alu', 4), ('weld', 1)],
     [('Panel Stamping', 'PRESS', 40), ('Robotic Spot Welding', 'BODY', 85)]),
    ('biw_x3', 'SA-BIW-X3', 'Body-in-White - SUV X3', 'subassembly', 'body', {},
     [('steel', 410), ('alu', 5), ('weld', 1)],
     [('Panel Stamping', 'PRESS', 50), ('Robotic Spot Welding', 'BODY', 100)]),
    ('pbd_s1', 'SA-PBD-S1', 'Painted Body - Sedan S1', 'subassembly', 'paint', {},
     [('biw_s1', 1), ('primer', 6), ('basecoat', 8), ('clear', 4)],
     [('Pre-treatment & E-Coat', 'PAINT', 45), ('Basecoat, Clear Coat & Bake', 'PAINT', 110)]),
    ('pbd_x3', 'SA-PBD-X3', 'Painted Body - SUV X3', 'subassembly', 'paint', {},
     [('biw_x3', 1), ('primer', 7), ('basecoat', 10), ('clear', 5)],
     [('Pre-treatment & E-Coat', 'PAINT', 50), ('Basecoat, Clear Coat & Bake', 'PAINT', 125)]),
    ('pwt_p15', 'SA-PWT-P15', 'Petrol Powertrain Module 1.5T', 'subassembly', 'powertrain', {},
     [('engine', 1), ('at6', 1), ('exhaust', 1), ('ecu', 1)],
     [('Engine & Transmission Dressing', 'PWT', 70)]),
    ('pwt_h18', 'SA-PWT-H18', 'Hybrid Powertrain Module 1.5T e-CVT', 'subassembly', 'powertrain', {},
     [('engine', 1), ('ecvt', 1), ('motor', 1), ('battery', 1), ('exhaust', 1), ('ecu', 1)],
     [('Hybrid Powertrain Assembly & HV Safety Check', 'PWT', 105)]),
    ('sedan', 'VH-S1-PET', 'Apex Sedan S1 1.5T Petrol', 'vehicle', 'vehicle',
     {'vehicle_segment': 'sedan', 'fuel_type': 'petrol', 'engine_power_kw': 110, 'model_year': 2026,
      'list_price': 27900.0},
     [('pbd_s1', 1), ('pwt_p15', 1), ('wheel17', 4), ('brake', 1), ('susp', 1), ('seats', 1),
      ('dash', 1), ('harness', 1), ('glass', 1), ('headlight', 1)],
     [('Chassis Marriage', 'FINAL', 55), ('Interior & Trim Assembly', 'FINAL', 80),
      ('End-of-Line Test & Rolling Road', 'EOL', 40)]),
    ('suv', 'VH-X3-HYB', 'Apex SUV X3 Hybrid', 'vehicle', 'vehicle',
     {'vehicle_segment': 'suv', 'fuel_type': 'hybrid', 'engine_power_kw': 165, 'model_year': 2026,
      'list_price': 38500.0},
     [('pbd_x3', 1), ('pwt_h18', 1), ('wheel19', 4), ('brake', 1), ('susp', 1), ('seats', 1),
      ('dash', 1), ('harness', 1), ('glass', 1), ('headlight', 1)],
     [('Chassis Marriage', 'FINAL', 60), ('Interior & Trim Assembly', 'FINAL', 90),
      ('End-of-Line Test & Rolling Road', 'EOL', 45)]),
]


def post_init_hook(env):
    _logger.info('Automotive ERP: loading demo dataset')
    ctx = dict(env.context, tracking_disable=True, mail_create_nolog=True, mail_notrack=True)
    # act as the administrator (in superuser mode) so records show a real owner, not OdooBot
    env = env(user=env.ref('base.user_admin'), su=True, context=ctx)
    company = env.company
    _setup_company(env, company)
    wcs = _create_workcenters(env)
    vendors, customers = _create_partners(env)
    products = _create_products(env, vendors)
    _create_boms(env, products, wcs)
    wh = env['stock.warehouse'].search([('company_id', '=', company.id)], limit=1)
    _initial_stock_and_reordering(env, products, wh)
    _maintenance(env, wcs)
    _purchasing(env, products, vendors)
    vins = _production(env, products)
    _quality(env, vins)
    _sales_and_finance(env, products, customers, vins)
    _marketing(env, customers)
    _global_enterprise(env, company, products, vins)
    _logger.info('Automotive ERP: demo dataset loaded')


# --------------------------------------------------------------------------- setup
def _setup_company(env, company):
    company.write({
        'name': 'Apex Motors Europe (HQ & Plant Plovdiv)',
        'auto_entity_role': 'hq', 'auto_region': 'emea', 'sequence': 1,
        'street': '1 Assembly Avenue', 'city': 'Plovdiv', 'zip': '4000',
        'country_id': env.ref('base.bg').id,
        'email': 'info@apexmotors.example', 'website': 'https://apexmotors.example',
    })
    settings = env['res.config.settings'].create({
        'group_mrp_routings': True,          # work orders / operations
        'group_stock_production_lot': True,  # serial numbers (VIN)
        'group_uom': True,                   # kg / litre units
        'group_stock_multi_locations': True,
    })
    settings.execute()
    if not company.chart_template:
        env['account.chart.template'].try_loading('generic_coa', company=company, install_demo=False)
    _set_currency(env, company, env.ref('base.EUR'))


def _set_currency(env, company, currency):
    """The generic chart of accounts defaults to USD; switch to the entity's local currency."""
    currency.active = True
    if company.currency_id != currency and not env['account.move.line'].sudo().search_count(
            [('company_id', '=', company.id)], limit=1):
        company.currency_id = currency
    env['product.pricelist'].sudo().search([('company_id', '=', company.id)]).currency_id = currency


def _create_workcenters(env):
    wcs = {}
    for code, name, cost, cap in WORKCENTERS:
        wcs[code] = env['mrp.workcenter'].create({
            'name': name, 'code': code, 'costs_hour': cost, 'default_capacity': cap,
            'time_efficiency': 100, 'oee_target': 85,
        })
    return wcs


def _create_partners(env):
    Partner = env['res.partner']
    vendors = {k: Partner.create({'name': n, 'is_company': True, 'supplier_rank': 1,
                                  'country_id': env.ref('base.%s' % c).id,
                                  'email': 'orders@%s.example' % n.split()[0].lower()})
               for k, n, c in SUPPLIERS}
    customers = {k: Partner.create({'name': n, 'is_company': True, 'customer_rank': 1,
                                    'country_id': env.ref('base.%s' % c).id, 'email': e})
                 for k, n, c, e in CUSTOMERS}
    return vendors, customers


def _uom(env, key):
    return env.ref({'unit': 'uom.product_uom_unit', 'kg': 'uom.product_uom_kgm',
                    'litre': 'uom.product_uom_litre'}[key])


def _create_products(env, vendors):
    Product = env['product.product']
    buy = env.ref('purchase_stock.route_warehouse0_buy')
    manufacture = env.ref('mrp.route_warehouse0_manufacture')
    categ_root = env['product.category'].create({'name': 'Automotive'})
    categs = {t: env['product.category'].create({'name': label, 'parent_id': categ_root.id})
              for t, label in [('vehicle', 'Vehicles'), ('subassembly', 'Sub-assemblies'),
                               ('component', 'Components'), ('raw', 'Raw Materials')]}
    products = {}
    for key, code, name, ptype, system, uom, cost, vendor, lead, _qty in PURCHASED:
        u = _uom(env, uom)
        products[key] = Product.create({
            'name': name, 'default_code': code, 'oem_part_number': code,
            'type': 'consu', 'is_storable': True, 'auto_part_type': ptype, 'auto_system': system,
            'categ_id': categs[ptype].id, 'uom_id': u.id, 'uom_po_id': u.id,
            'standard_price': cost, 'list_price': 0.0, 'sale_ok': False, 'purchase_ok': True,
            'route_ids': [(6, 0, buy.ids)],
            'seller_ids': [(0, 0, {'partner_id': vendors[vendor].id, 'price': cost,
                                   'delay': lead, 'min_qty': 1})],
        })
    for key, code, name, ptype, system, extra, _comps, _ops in MANUFACTURED:
        vals = {
            'name': name, 'default_code': code, 'oem_part_number': code,
            'type': 'consu', 'is_storable': True, 'auto_part_type': ptype, 'auto_system': system,
            'categ_id': categs[ptype].id, 'sale_ok': ptype == 'vehicle', 'purchase_ok': False,
            'list_price': 0.0,
            'route_ids': [(6, 0, manufacture.ids)],
        }
        if ptype == 'vehicle':
            vals.update(tracking='serial', invoice_policy='delivery')
        vals.update(extra)
        products[key] = Product.create(vals)
    return products


def _create_boms(env, products, wcs):
    for key, code, _name, _t, _s, _e, comps, ops in MANUFACTURED:
        env['mrp.bom'].create({
            'product_tmpl_id': products[key].product_tmpl_id.id, 'product_qty': 1,
            'type': 'normal', 'code': 'BOM-%s' % code,
            'bom_line_ids': [(0, 0, {'product_id': products[c].id, 'product_qty': q}) for c, q in comps],
            'operation_ids': [(0, 0, {'name': n, 'workcenter_id': wcs[wc].id, 'time_mode': 'manual',
                                      'time_cycle_manual': m, 'sequence': i * 10})
                              for i, (n, wc, m) in enumerate(ops, 1)],
        })
    # Finance: roll up manufacturing cost (components + operations) bottom-up
    for key in ['biw_s1', 'biw_x3', 'pbd_s1', 'pbd_x3', 'pwt_p15', 'pwt_h18', 'sedan', 'suv']:
        products[key].button_bom_cost()


def _initial_stock_and_reordering(env, products, wh):
    Quant = env['stock.quant']
    loc = wh.lot_stock_id
    for key, *_rest, qty in PURCHASED:
        Quant.with_context(inventory_mode=True).create({
            'product_id': products[key].id, 'location_id': loc.id, 'inventory_quantity': qty,
        }).action_apply_inventory()
        env['stock.warehouse.orderpoint'].create({
            'product_id': products[key].id, 'warehouse_id': wh.id, 'location_id': loc.id,
            'product_min_qty': qty * 0.4, 'product_max_qty': qty * 1.5, 'trigger': 'manual',
        })


def _maintenance(env, wcs):
    Cat = env['maintenance.equipment.category']
    cats = {n: Cat.create({'name': n}) for n in ['Presses', 'Robots', 'Test Equipment', 'Tooling']}
    equipment = [
        ('2000t Transfer Press Line', 'Presses', 'PRS-2000-01', 'Press Shop'),
        ('Spot-Welding Robot Cell A', 'Robots', 'WR-A-6AX', 'Body Shop'),
        ('Spot-Welding Robot Cell B', 'Robots', 'WR-B-6AX', 'Body Shop'),
        ('Electrostatic Paint Robot Line', 'Robots', 'PR-ES-04', 'Paint Shop'),
        ('DC Nutrunner Torque Station', 'Tooling', 'TQ-DC-12', 'Final Assembly'),
        ('Rolling Road Dynamometer', 'Test Equipment', 'DYN-RR-01', 'End-of-Line'),
        ('Wheel Alignment Bench', 'Test Equipment', 'ALN-03', 'End-of-Line'),
    ]
    today = fields.Date.today()
    for i, (name, cat, serial, location) in enumerate(equipment):
        eq = env['maintenance.equipment'].create({
            'name': name, 'category_id': cats[cat].id, 'serial_no': serial, 'location': location,
        })
        env['maintenance.request'].create({
            'name': 'Preventive maintenance - %s' % name, 'equipment_id': eq.id,
            'maintenance_type': 'preventive', 'schedule_date': today + timedelta(days=3 + i * 4),
            'duration': 4.0, 'recurring_maintenance': True, 'repeat_interval': 3, 'repeat_unit': 'month',
        })
    env['maintenance.request'].create({
        'name': 'Welding robot B: electrode tip wear alarm',
        'equipment_id': env['maintenance.equipment'].search([('serial_no', '=', 'WR-B-6AX')]).id,
        'maintenance_type': 'corrective', 'priority': '3', 'schedule_date': today,
    })


# --------------------------------------------------------------------------- inventory / purchasing
def _receive(picking):
    for move in picking.move_ids:
        move.quantity = move.product_uom_qty
        move.picked = True
    picking.with_context(skip_backorder=True, skip_sms=True).button_validate()


def _post_bills(po):
    po.action_create_invoice()
    bills = po.invoice_ids.filtered(lambda m: m.state == 'draft')
    bills.write({'invoice_date': fields.Date.today()})
    bills.action_post()
    return bills


def _pay(env, moves):
    env['account.payment.register'].with_context(
        active_model='account.move', active_ids=moves.ids).create({}).action_create_payments()


def _purchasing(env, products, vendors):
    PO = env['purchase.order']
    # 1) Steel & paint: ordered, received, billed and paid
    for vendor, lines in [('steel', [('steel', 4000), ('alu', 40)]),
                          ('paint', [('primer', 120), ('basecoat', 150), ('clear', 80)])]:
        po = PO.create({'partner_id': vendors[vendor].id, 'order_line': [
            (0, 0, {'product_id': products[k].id, 'product_qty': q}) for k, q in lines]})
        po.button_confirm()
        _receive(po.picking_ids)
        _pay(env, _post_bills(po))
    # 2) HV batteries & e-motors: confirmed, in transit (shortage for hybrid SUVs)
    po = PO.create({'partner_id': vendors['volt'].id, 'order_line': [
        (0, 0, {'product_id': products['battery'].id, 'product_qty': 12}),
        (0, 0, {'product_id': products['motor'].id, 'product_qty': 12})]})
    po.button_confirm()
    # 3) Powertrain parts: received and billed, not yet paid
    po = PO.create({'partner_id': vendors['pwt'].id, 'order_line': [
        (0, 0, {'product_id': products['engine'].id, 'product_qty': 6}),
        (0, 0, {'product_id': products['at6'].id, 'product_qty': 6})]})
    po.button_confirm()
    _receive(po.picking_ids)
    _post_bills(po)
    # 4) Tyres: request for quotation only
    PO.create({'partner_id': vendors['tyre'].id, 'order_line': [
        (0, 0, {'product_id': products['wheel17'].id, 'product_qty': 40}),
        (0, 0, {'product_id': products['wheel19'].id, 'product_qty': 24})]})


# --------------------------------------------------------------------------- production
def _make_mo(env, product, qty):
    mo = env['mrp.production'].create({'product_id': product.id, 'product_qty': qty})
    mo.action_confirm()
    return mo


def _finish_mo(mo):
    mo.action_assign()
    if mo.product_id.tracking == 'serial':
        mo.action_generate_serial()
    else:
        mo.qty_producing = mo.product_qty
        mo._set_qty_producing()
    mo.move_raw_ids.picked = True
    res = mo.with_context(skip_backorder=True, skip_consumption=True,
                          skip_redirection=True).button_mark_done()
    if mo.state != 'done':
        raise ValueError('MO %s could not be completed: %s' % (mo.name, res))
    return mo.lot_producing_id


def _production(env, products):
    # Sub-assemblies (Press -> Body -> Paint, Powertrain)
    for key, qty in [('biw_s1', 6), ('pbd_s1', 6), ('pwt_p15', 6),
                     ('biw_x3', 3), ('pbd_x3', 3), ('pwt_h18', 3)]:
        _finish_mo(_make_mo(env, products[key], qty))
    # Finished vehicles: one MO per vehicle so each gets its own VIN
    vins = {'sedan': env['stock.lot'], 'suv': env['stock.lot']}
    for key, count in [('sedan', 5), ('suv', 2)]:
        for _i in range(count):
            vins[key] |= _finish_mo(_make_mo(env, products[key], 1))
    # Work in progress: one sedan on the final assembly line, two SUVs waiting for HV batteries
    wip = _make_mo(env, products['sedan'], 1)
    wip.action_assign()
    wip.workorder_ids[:1].button_start()
    for _i in range(2):
        _make_mo(env, products['suv'], 1)
    _make_mo(env, products['pwt_h18'], 2)
    return vins


def _quality(env, vins):
    Insp = env['automotive.quality.inspection']
    all_vins = vins['sedan'] | vins['suv']
    failed_vin = vins['sedan'][-1]
    pending_vin = vins['suv'][-1]
    for insp in Insp.search([('lot_id', 'in', all_vins.ids)]):
        if insp.lot_id == pending_vin:
            continue  # stays "To Inspect"
        insp.action_start()
        if insp.lot_id == failed_vin:
            water = insp.line_ids.filtered(lambda l: l.category == 'water')
            water.write({'result': 'fail', 'note': 'Leak at rear left door seal - rework required'})
            insp.line_ids.filtered(lambda l: l.category == 'paint')[:1].write(
                {'result': 'pass', 'measurement': '104 µm'})
        else:
            insp.line_ids.filtered(lambda l: l.category == 'paint')[1:2].write({'measurement': '108 µm'})
            insp.line_ids.filtered(lambda l: l.category == 'safety')[:1].write({'measurement': '5.9 kN'})
        insp.action_pass_all() if insp.lot_id != failed_vin else \
            insp.line_ids.filtered(lambda l: l.result == 'pending').write({'result': 'pass'})
        insp.action_validate()


# --------------------------------------------------------------------------- sales & finance
def _deliver(order, lots):
    picking = order.picking_ids.filtered(lambda p: p.state not in ('done', 'cancel'))
    picking.action_assign()
    for move in picking.move_ids:
        move.move_line_ids.unlink()
        for lot in lots[:int(move.product_uom_qty)]:
            move.move_line_ids = [(0, 0, {
                'product_id': move.product_id.id, 'lot_id': lot.id, 'quantity': 1,
                'location_id': move.location_id.id, 'location_dest_id': move.location_dest_id.id,
                'product_uom_id': move.product_uom.id,
            })]
        move.picked = True
    picking.with_context(skip_backorder=True, skip_sms=True).button_validate()


def _sales_and_finance(env, products, customers, vins):
    SO = env['sale.order']
    passed = env['automotive.quality.inspection'].search([('state', '=', 'passed')]).mapped('lot_id')
    sedans_ok = vins['sedan'] & passed
    suvs_ok = vins['suv'] & passed

    def order(cust, key, qty, discount=0.0):
        return SO.create({'partner_id': customers[cust].id, 'order_line': [
            (0, 0, {'product_id': products[key].id, 'product_uom_qty': qty, 'discount': discount})]})

    # City Motors: 3 sedans - delivered (passed VINs only), invoiced and paid
    so = order('city', 'sedan', 3, 4.0)
    so.action_confirm()
    _deliver(so, sedans_ok)
    inv = so._create_invoices()
    inv.action_post()
    _pay(env, inv)
    # Highway Auto: 1 SUV - delivered and invoiced, payment outstanding
    so = order('highway', 'suv', 1)
    so.action_confirm()
    _deliver(so, suvs_ok)
    so._create_invoices().action_post()
    # Green Mobility Leasing: 5 SUVs confirmed - order backlog drives production
    order('green', 'suv', 5, 6.0).action_confirm()
    # Fleet Rent: quotation for 10 sedans (linked to a CRM opportunity in _marketing)
    order('fleet', 'sedan', 10, 8.0)


# --------------------------------------------------------------------------- marketing
def _marketing(env, customers):
    Tag = env['crm.tag']
    tags = {n: Tag.create({'name': n}) for n in ['Dealer', 'Fleet', 'Leasing', 'Hybrid', 'Petrol', 'Export']}
    Campaign = env['utm.campaign']
    launch = Campaign.create({'name': 'SUV X3 Hybrid Launch 2026'})
    fleet_prog = Campaign.create({'name': 'Fleet Electrification Programme'})
    dealer_cmp = Campaign.create({'name': 'Dealer Network Expansion - Balkans'})
    src_show = env['utm.source'].create({'name': 'Auto Show Sofia 2026'})
    src_web = env['utm.source'].search([('name', 'ilike', 'Search engine')], limit=1) or \
        env['utm.source'].create({'name': 'Website'})
    medium_email = env.ref('utm.utm_medium_email', raise_if_not_found=False)

    stages = env['crm.stage'].search([], order='sequence')
    st = {s.name: s for s in stages}
    new, qual, prop = (st.get('New'), st.get('Qualified'), st.get('Proposition'))
    won = stages.filtered('is_won')[:1]

    Lead = env['crm.lead']
    opps = [
        ('Fleet Rent - 10 x Sedan S1 renewal', customers['fleet'], 255000, prop, fleet_prog, ['Fleet', 'Petrol']),
        ('Green Mobility - 5 x SUV X3 Hybrid lease fleet', customers['green'], 181000, won, fleet_prog, ['Leasing', 'Hybrid']),
        ('Highway Auto - SUV X3 showroom stock', customers['highway'], 115500, qual, launch, ['Dealer', 'Hybrid']),
        ('City Motors - Q1 Sedan allocation', customers['city'], 133900, qual, dealer_cmp, ['Dealer', 'Petrol']),
    ]
    for name, partner, revenue, stage, campaign, tag_names in opps:
        lead = Lead.create({
            'name': name, 'type': 'opportunity', 'partner_id': partner.id,
            'expected_revenue': revenue, 'stage_id': stage.id if stage else False,
            'campaign_id': campaign.id, 'source_id': src_show.id,
            'medium_id': medium_email.id if medium_email else False,
            'tag_ids': [(6, 0, [tags[t].id for t in tag_names])],
        })
        if name.startswith('Fleet Rent'):
            env['sale.order'].search([('partner_id', '=', partner.id), ('state', '=', 'draft')]).write(
                {'opportunity_id': lead.id, 'campaign_id': campaign.id})
    leads = [
        ('Adriatic Car Hire - 20 hybrids enquiry', 'Adriatic Car Hire', 'Marko Petrovic', 'fleet@adriatic-hire.example', launch, ['Fleet', 'Hybrid']),
        ('Danube Motors - become an Apex dealer', 'Danube Motors', 'Elena Ionescu', 'elena@danubemotors.example', dealer_cmp, ['Dealer', 'Export']),
        ('Municipal fleet tender - 12 SUVs', 'Varna Municipality', 'Procurement Office', 'tenders@varna.example', fleet_prog, ['Fleet', 'Hybrid']),
        ('Web form: SUV X3 test drive request', False, 'Ivan Georgiev', 'ivan.g@mail.example', launch, ['Hybrid']),
    ]
    for name, company, contact, email, campaign, tag_names in leads:
        Lead.create({
            'name': name, 'type': 'lead', 'partner_name': company or False, 'contact_name': contact,
            'email_from': email, 'campaign_id': campaign.id, 'source_id': src_web.id,
            'stage_id': new.id if new else False,
            'tag_ids': [(6, 0, [tags[t].id for t in tag_names])],
        })

    # Email marketing: mailing lists + launch newsletter draft
    MList = env['mailing.list']
    dealer_list = MList.create({'name': 'Dealer Network'})
    fleet_list = MList.create({'name': 'Fleet & Leasing Prospects'})
    for name, email, lst in [
        ('City Motors Dealership', 'sales@citymotors.example', dealer_list),
        ('Highway Auto Group', 'orders@highwayauto.example', dealer_list),
        ('Danube Motors', 'elena@danubemotors.example', dealer_list),
        ('Fleet Rent Co.', 'procurement@fleetrent.example', fleet_list),
        ('Green Mobility Leasing', 'fleet@greenmobility.example', fleet_list),
        ('Adriatic Car Hire', 'fleet@adriatic-hire.example', fleet_list),
    ]:
        env['mailing.contact'].create({'name': name, 'email': email, 'list_ids': [(6, 0, lst.ids)]})
    body = ('<div style="font-family:Arial,sans-serif;max-width:600px">'
            '<h1 style="color:#1e407d">Meet the Apex SUV X3 Hybrid</h1>'
            '<p>165 kW system power, 4.9 l/100 km and room for five. Dealer allocations for Q1 2026 are open now.</p>'
            '<p><a href="https://apexmotors.example/x3" style="background:#f5a623;color:#fff;padding:10px 18px;'
            'text-decoration:none;border-radius:4px">Reserve showroom units</a></p></div>')
    for subject, lists, campaign in [
        ('Launch: the all-new Apex SUV X3 Hybrid', dealer_list | fleet_list, launch),
        ('Fleet Electrification: hybrid TCO calculator inside', fleet_list, fleet_prog),
    ]:
        env['mailing.mailing'].create({
            'subject': subject, 'mailing_type': 'mail', 'body_html': body, 'body_arch': body,
            'mailing_model_id': env.ref('mass_mailing.model_mailing_list').id,
            'contact_list_ids': [(6, 0, lists.ids)], 'campaign_id': campaign.id,
        })


# --------------------------------------------------------------------------- global enterprise
SUBSIDIARIES = [
    ('na', 'Apex Motors North America Inc.', 'us', 'USD', 'americas', 'Detroit', 1.08),
    ('apac', 'Apex Motors Asia-Pacific Pte. Ltd.', 'sg', 'SGD', 'apac', 'Singapore', 1.45),
]

DEPLOYMENT = {
    'hq': [
        ('production', 'on_premise', 'odoo-plant-plovdiv (on-prem, plant data centre)',
         'Manufacturing, Maintenance, Automotive MFG', 'sync_up', 'Event queue, batch every 15 min',
         'Shop floor must keep running if the WAN link fails; low-latency work-centre terminals; '
         'OT network segregated from the internet.'),
        ('quality', 'on_premise', 'odoo-plant-plovdiv (on-prem, plant data centre)',
         'Automotive EOL Inspections', 'sync_up', 'Every 15 min',
         'Inspection stations sit on the line next to the VIN data; IATF 16949 traceability kept at the plant.'),
        ('inventory', 'on_premise', 'odoo-plant-plovdiv (on-prem, plant data centre)',
         'Inventory, Purchase receipts, Replenishment', 'bidirectional', 'Every 5 min',
         'Barcode scanning needs local response times; stock levels pushed to the cloud for '
         'available-to-promise in Sales.'),
        ('sales', 'cloud', 'odoo-group-cloud (Odoo.sh, EU region)', 'Sales, CRM', 'sync_down',
         'Confirmed orders pushed to plant every 5 min',
         'Dealers and sales reps in many countries need access from anywhere.'),
        ('finance', 'cloud', 'odoo-group-cloud (Odoo.sh, EU region)', 'Invoicing / Accounting, multi-currency',
         'master', 'Nightly group consolidation',
         'Single general ledger for group consolidation, multi-currency and auditor access.'),
        ('marketing', 'cloud', 'odoo-group-cloud (Odoo.sh, EU region)', 'CRM, Email Marketing', 'master',
         'n/a', 'Internet-facing campaigns with no dependency on the plant.'),
    ],
    'sales': [
        ('inventory', 'cloud', 'odoo-group-cloud (Odoo.sh)', 'Inventory (distribution centre)', 'bidirectional',
         'Every 15 min', 'Distribution centre only, no production: a cloud warehouse is enough.'),
        ('sales', 'cloud', 'odoo-group-cloud (Odoo.sh)', 'Sales, CRM', 'master', 'n/a',
         'Regional dealer network served from the shared group cloud.'),
        ('finance', 'cloud', 'odoo-group-cloud (Odoo.sh)', 'Invoicing / Accounting (local currency)', 'master',
         'Nightly group consolidation', 'Local statutory books in local currency, consolidated at group level.'),
        ('marketing', 'cloud', 'odoo-group-cloud (Odoo.sh)', 'CRM, Email Marketing', 'master', 'n/a',
         'Regional campaigns run centrally.'),
    ],
}


def _deployment_map(env, company, role):
    for seq, (func, dep, system, apps, integ, freq, why) in enumerate(DEPLOYMENT[role], 1):
        env['automotive.deployment.function'].create({
            'company_id': company.id, 'sequence': seq, 'function': func, 'deployment': dep,
            'system': system, 'odoo_apps': apps, 'integration': integ,
            'sync_frequency': freq, 'rationale': why,
        })


def _global_enterprise(env, hq, products, vins):
    _deployment_map(env, hq, 'hq')
    admin = env.ref('base.user_admin')
    subs = {}
    for key, name, country, cur, region, city, rate in SUBSIDIARIES:
        currency = env.ref('base.%s' % cur)
        currency.active = True
        env['res.currency.rate'].create({'currency_id': currency.id, 'rate': rate, 'company_id': hq.id,
                                         'name': fields.Date.today()})
        company = env['res.company'].create({
            'name': name, 'country_id': env.ref('base.%s' % country).id, 'currency_id': currency.id,
            'city': city, 'auto_entity_role': 'sales', 'sequence': 10, 'auto_region': region,
            'email': 'info-%s@apexmotors.example' % key,
        })
        admin.company_ids = [(4, company.id)]
        env.user.company_ids = [(4, company.id)]
        cenv = env(context=dict(env.context, allowed_company_ids=[company.id] + [hq.id]))
        cenv['account.chart.template'].try_loading('generic_coa', company=company, install_demo=False)
        _set_currency(env, company, currency)
        _deployment_map(env, company, 'sales')
        if not env['stock.warehouse'].sudo().search_count([('company_id', '=', company.id)]):
            cenv['stock.warehouse'].with_company(company).create({
                'name': '%s Distribution Centre' % city, 'code': key.upper()[:5], 'company_id': company.id,
                'partner_id': company.partner_id.id,
            })
        subs[key] = company

    # Inter-company supply: the EU plant sells a finished, inspection-passed sedan to Apex NA
    na = subs['na']
    passed = env['automotive.quality.inspection'].search([('state', '=', 'passed')]).mapped('lot_id')
    free_vins = (vins['sedan'] & passed).filtered(lambda l: l.product_qty > 0)
    if free_vins:
        so = env['sale.order'].create({
            'partner_id': na.partner_id.id, 'client_order_ref': 'Inter-company: NA launch stock',
            'order_line': [(0, 0, {'product_id': products['sedan'].id, 'product_uom_qty': 1,
                                   'price_unit': 22500.0})],
        })
        so.action_confirm()
        _deliver(so, free_vins)
        so._create_invoices().action_post()
    naenv = env(context=dict(env.context, allowed_company_ids=[na.id]))
    po = naenv['purchase.order'].with_company(na).create({
        'partner_id': hq.partner_id.id, 'company_id': na.id, 'partner_ref': 'Inter-company: NA launch stock',
        'picking_type_id': naenv['stock.picking.type'].search(
            [('code', '=', 'incoming'), ('company_id', '=', na.id)], limit=1).id,
        'currency_id': na.currency_id.id,
        'order_line': [(0, 0, {'product_id': products['sedan'].id, 'product_qty': 1,
                               'price_unit': 22500.0 * 1.08})],
    })
    po.button_confirm()

    # Regional sales & marketing in the subsidiaries
    us_dealer = env['res.partner'].create({'name': 'Liberty Auto Mall', 'is_company': True, 'customer_rank': 1,
                                           'country_id': env.ref('base.us').id, 'company_id': na.id,
                                           'email': 'buyers@libertyauto.example'})
    naenv['sale.order'].with_company(na).create({
        'partner_id': us_dealer.id, 'company_id': na.id,
        'order_line': [(0, 0, {'product_id': products['sedan'].id, 'product_uom_qty': 4,
                               'price_unit': 31900.0})],
    })
    apenv = env(context=dict(env.context, allowed_company_ids=[subs['apac'].id]))
    apenv['crm.lead'].with_company(subs['apac']).create({
        'name': 'Singapore ride-hailing fleet - 30 x SUV X3 Hybrid', 'type': 'opportunity',
        'partner_name': 'LionCity Rides', 'company_id': subs['apac'].id, 'expected_revenue': 1650000,
    })
    naenv['crm.lead'].with_company(na).create({
        'name': 'Liberty Auto Mall - dealer franchise agreement', 'type': 'opportunity',
        'partner_id': us_dealer.id, 'company_id': na.id, 'expected_revenue': 600000,
    })
