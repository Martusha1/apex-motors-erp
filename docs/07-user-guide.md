# 7. User Guide: the Six Workflows

Log in at http://localhost:8069 (demo: `admin` / `admin`) and open the **Automotive** app.
Use the company switcher (top-right) to change legal entity.

## Menu map

| Menu | Function | Items |
|---|---|---|
| Engineering | Production | Vehicle Models · Parts & Sub-assemblies · Bills of Materials · Production Lines |
| Production | Production | Manufacturing Orders · Vehicle Registry (VIN) · Plant Equipment |
| Quality | Quality | EOL Inspections |
| Inventory | Inventory | Stock on Hand · Transfers · Replenishment · Purchase Orders · Suppliers |
| Sales | Sales | Quotations · Dealer Orders · Dealers & Fleet Customers |
| Finance | Finance | Customer Invoices · Supplier Bills · Customer Payments · Supplier Payments · Vehicle Cost & Margin |
| Marketing | Marketing | Lead Pipeline · Campaigns · Email Marketing · Mailing Lists |
| Enterprise | Cross-function | Legal Entities · Hybrid Deployment Map · Integration Log · Plant Vehicle Status (Synced) |

## Production

- **Vehicle Models**: the *Automotive* tab on each product holds segment, fuel type, power,
  model year and OEM part number. The *VINs Built* button lists every vehicle built.
- **Bills of Materials**: three levels. For example, *Apex Sedan S1* ← *Painted Body S1* ←
  *Body-in-White S1* ← steel coil, aluminium panels, weld kit. Each BOM has its operations.
- **Production Lines**: Press Shop, Body Shop, Paint Shop, Powertrain Assembly, Final
  Assembly Line, End-of-Line Testing, each with an hourly cost and capacity.
- **Manufacturing Orders**: confirm → start work orders → *Produce All*. For vehicles a VIN
  (`WAPX1MFG0TS1000xx`) is generated automatically.
- **Plant Equipment**: presses, welding and paint robots, torque station, dynamometer, with
  recurring preventive maintenance.

## Quality

1. Open **Quality → EOL Inspections**, or the **EOL Inspection** button on a vehicle MO.
2. *Start Inspection*, then set each checkpoint to Pass/Fail and enter measurements.
   *Mark Pending as Pass* speeds this up.
3. *Validate*. Any failed checkpoint gives **Failed** (red ribbon); otherwise **Passed**.
4. The *graph* view shows pass/fail by model.

## Inventory

- **Replenishment** lists parts below their reorder rule and lets you order them in one click.
- **Purchase Orders**: RFQ → confirm → *Receive* → *Create Bill*.
- **Transfers**: receipts, deliveries (VINs chosen on delivery) and manufacturing moves.

## Sales

- Create a quotation → *Confirm* → *Delivery* (pick the VINs) → *Create Invoice*.
- Vehicles are invoiced on **delivered** quantities.
- Quotations can come from CRM opportunities and from the REST API (`DMS-…` reference).

## Finance

- **Customer Invoices / Supplier Bills**: post them, then *Register Payment*.
- **Vehicle Cost & Margin**: BOM cost roll-up per model and sub-assembly. *Recompute Cost*
  refreshes it after price changes.
- Each legal entity keeps its own books in its own currency (EUR, USD, SGD).

## Marketing

- **Campaigns** group leads, emails and quotations.
- **Lead Pipeline**: New → Qualified → Proposition → Won.
- **Email Marketing**: newsletters to the *Dealer Network* and *Fleet & Leasing Prospects*
  lists. Sending needs an outgoing mail server.

## Enterprise

- **Legal Entities** shows the role and region of each company and its deployment map tab.
- **Hybrid Deployment Map** (list + pivot) shows which function runs on-premise or in the
  cloud for each entity.
- **Integration Log** holds every API call and sync batch with its JSON payload.
- **Plant Vehicle Status (Synced)** is the cloud-side copy of the plant's VINs.

## Suggested live demo (≈10 minutes)

1. **Marketing**: the *Fleet Electrification* campaign, then the Fleet Rent opportunity and its quotation.
2. **Sales**: Green Mobility's confirmed order for 5 SUVs (backlog).
3. **Production**: a waiting SUV MO shows the HV battery shortage. **Inventory → Purchase
   Orders** shows the VoltCell batteries in transit.
4. **Production**: finish the in-progress sedan MO. A VIN is generated.
5. **Quality**: the MO's EOL Inspection → Start → Mark Pending as Pass → Validate.
6. **Sales / Inventory**: deliver the VIN on a dealer order. **Finance**: invoice and register payment.
7. **Finance**: Vehicle Cost & Margin.
8. **Integrations**: run `dms_client.py vehicle <VIN>`, then the sync job, then open the Integration Log.
9. **Enterprise**: switch to Apex NA (USD), then show the Hybrid Deployment Map pivot.
