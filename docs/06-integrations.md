# 6. Integrations

## 6.1 Integration landscape

```mermaid
flowchart LR
    subgraph PLANT[On-premise plant ERP]
        P[Odoo + automotive_mfg]
    end
    subgraph CLOUD[Cloud ERP]
        C[Odoo + automotive_mfg]
    end
    DMS[Dealer Management Systems] -->|REST /api/v1/automotive| C
    P <-->|Hybrid sync<br/>XML-RPC| C
    C -->|SMTP| MAIL[Email / newsletters]
    C -->|UBL / Peppol| EINV[E-invoicing network]
    C -->|CSV / statement import| BANK[Banks]
    C -->|read replica / SQL| BI[BI tool, e.g. Power BI]
    SUP[Suppliers] -.->|planned: EDI ASN / DESADV| P
    MES[Line PLCs / IoT] -.->|planned: MES / IoT box| P
```

| # | Integration | Status | Protocol | Direction |
|---|---|---|---|---|
| I-1 | **Hybrid plant ↔ cloud sync** | ✅ Implemented & tested | XML-RPC + API keys | Bi-directional |
| I-2 | **Dealer Management System REST API** | ✅ Implemented & tested | REST/JSON over HTTP(S), bearer token | Inbound |
| I-3 | **Integration log** (audit trail) | ✅ Implemented | Internal | – |
| I-4 | Email (campaigns, documents, notifications) | ⚙️ Built into Odoo (configure SMTP) | SMTP / IMAP | Outbound / inbound |
| I-5 | E-invoicing (UBL / Peppol BIS 3) | ⚙️ Built into Odoo Community (`account_edi_ubl_cii`) | XML UBL | Outbound |
| I-6 | Bank statements & payments | ⚙️ Built-in CSV import; online bank sync needs Enterprise | CSV / file | Inbound |
| I-7 | Business intelligence | ⚙️ Read-only PostgreSQL user or Odoo pivot export | SQL / XLSX | Outbound |
| I-8 | Supplier EDI (ASN, invoices) | 🗺 Planned | EDIFACT / VDA via EDI gateway | Inbound |
| I-9 | Shop-floor PLC / IoT (torque tools, test benches) | 🗺 Planned | OPC UA / MQTT through an IoT box | Inbound |

## 6.2 I-1 Hybrid plant ↔ cloud sync

**Purpose:** keep the on-premise plant and the cloud ERP consistent without a permanent link, so
production can carry on through a WAN outage.

| | |
|---|---|
| Script | [`integrations/hybrid_sync/plant_to_cloud_sync.py`](../integrations/hybrid_sync/plant_to_cloud_sync.py) |
| Config | `sync.ini` (copy of [`sync.example.ini`](../integrations/hybrid_sync/sync.example.ini)); never committed |
| Schedule | cron / systemd timer every 15 minutes on the plant server |
| Auth | Odoo user API keys for both instances |
| Dependencies | Python standard library only |

**Flow:**

```mermaid
sequenceDiagram
    participant J as Sync job (plant server)
    participant P as Plant ERP (on-prem)
    participant C as Cloud ERP
    J->>P: authenticate (API key)
    J->>C: authenticate (API key)
    J->>P: search_read stock.lot (vehicles), inspections, MOs, deliveries
    P-->>J: VIN rows
    J->>C: automotive.plant.vehicle.status.upsert_from_plant(plant, rows)
    C-->>J: [created, updated]
    Note over C: Integration Log entry (inbound, hybrid_sync)
    J->>C: search_read sale.order.line (confirmed, vehicles)
    C-->>J: open dealer demand
    J->>P: automotive.integration.log.log(dealer_demand, rows)
```

**Run it:**

```bash
cp integrations/hybrid_sync/sync.example.ini integrations/hybrid_sync/sync.ini   # add API keys
python3 integrations/hybrid_sync/plant_to_cloud_sync.py --config integrations/hybrid_sync/sync.ini --dry-run
python3 integrations/hybrid_sync/plant_to_cloud_sync.py --config integrations/hybrid_sync/sync.ini
```

**Test result (demo):** first run `7 created, 0 updated`, second run `0 created, 7 updated`
(idempotent). Results are visible in **Automotive → Enterprise → Plant Vehicle Status (Synced)**
and **Integration Log**.

In the local demo, *plant* and *cloud* point to the same Odoo database. In production they are
two instances that both have the `automotive_mfg` module.

## 6.3 I-2 Dealer Management System REST API

Base URL: `https://<host>/api/v1/automotive`. Authentication header:
`Authorization: Bearer <Odoo API key>` (create one under *Preferences → Account Security → New API Key*).

| Method | Endpoint | Description | Responses |
|---|---|---|---|
| GET | `/models` | Vehicle catalogue: code, specs, dealer price, currency, on-hand | 200 |
| GET | `/vehicles?status=` | VIN registry. Optional filter `released`, `delivered`, `quality_hold`, `awaiting_inspection` | 200 |
| GET | `/vehicles/{vin}` | Track one vehicle: MO, build date, quality result, delivery | 200, 404 |
| POST | `/dealer-orders` | Create a quotation for a dealer | 201, 400, 422 |

**Example: track a vehicle**

```bash
curl -s -H "Authorization: Bearer $APEX_API_KEY" \
  http://localhost:8069/api/v1/automotive/vehicles/WAPX1MFG0TS100005
```

```json
{
  "vin": "WAPX1MFG0TS100005",
  "model": "Apex Sedan S1 1.5T Petrol",
  "model_code": "VH-S1-PET",
  "manufacturing_order": "WH/MO/00011",
  "quality": {"reference": "EOL/2026/0005", "status": "failed", "pass_rate": 91.67},
  "status": "quality_hold",
  "delivered_to": null
}
```

**Example: create a dealer order**

```bash
curl -s -X POST -H "Authorization: Bearer $APEX_API_KEY" -H "Content-Type: application/json" \
  -d '{"dealer": "City Motors Dealership", "reference": "DMS-0042",
       "lines": [{"model_code": "VH-S1-PET", "quantity": 2}]}' \
  http://localhost:8069/api/v1/automotive/dealer-orders
# 201 {"order": "S00007", "state": "draft", "amount_total": 64170.0, "currency": "EUR"}
```

A ready-made Python client is in [`integrations/dealer_api/dms_client.py`](../integrations/dealer_api/dms_client.py).

**Tested:** all four endpoints return the expected data; unknown VIN → 404; invalid key → 401.

## 6.4 I-3 Integration log

Every API order and sync batch is written to `automotive.integration.log` with direction,
channel, reference, source and the JSON payload. Menu: **Automotive → Enterprise → Integration Log**.
Writing logs over RPC is limited to manager, salesperson and integration users.

## 6.5 Built-in Odoo integrations (configuration only)

| Integration | How to enable |
|---|---|
| Outgoing email (SMTP) | *Settings → Technical → Outgoing Mail Servers* |
| E-invoicing UBL / Peppol | Install `account_edi_ubl_cii`, then set the format on the customer |
| Bank statement import | *Invoicing → Bank journal → Import* (CSV) |
| Payment providers (Stripe, PayPal, …) | *Invoicing → Configuration → Payment Providers* |
| Calendar (Google / Outlook) | *Settings → Integrations* |

## 6.6 Security considerations

- Use API keys, not passwords, for machine access. Give each integration its own Odoo user with
  only the groups it needs, and rotate keys regularly.
- Use HTTPS only in production (nginx reverse proxy / Odoo.sh TLS).
- `sync.ini` holds secrets and is excluded by `.gitignore`.
- The REST API validates every input (dealer must exist, model codes must be vehicles,
  quantities must be positive) and returns precise error codes.
