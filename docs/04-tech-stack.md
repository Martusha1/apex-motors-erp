# 4. Tech Stack

## 4.1 Overview

| Layer | Technology | Version | Role |
|---|---|---|---|
| ERP platform | **Odoo Community** | 18.0 | Business apps, ORM, workflow engine, web client |
| Language (server) | **Python** | 3.12 | Odoo framework and the custom module |
| Database | **PostgreSQL** | 16 | Transactional data store (one database per instance) |
| Web client | **OWL** (Odoo Web Library) + QWeb templates | Odoo 18 | Single-page app: list, form, kanban, pivot and graph views |
| Views / data | **XML** | – | Views, menus, actions, sequences, security |
| Access control | Odoo ACLs (`ir.model.access.csv`) + user groups | – | Role-based access per function |
| HTTP server | Werkzeug (built into Odoo) | – | Web UI, RPC and REST endpoints |
| APIs | **XML-RPC / JSON-RPC** (built-in), **REST** (custom controller) | – | Hybrid sync, dealer integrations |
| API authentication | Odoo user **API keys** (bearer token) | – | Machine-to-machine access |
| Integration job | Python standard library (`xmlrpc.client`, `configparser`) | 3.x | Plant ↔ cloud sync, no extra dependencies |
| Diagrams | Mermaid | – | ERD, use case, process diagrams (rendered by GitHub) |
| Version control | Git + GitHub | – | Source, docs, presentation |

## 4.2 Architecture

```mermaid
flowchart TB
    subgraph Users
        U1[Plant staff<br/>browser / terminals]
        U2[Sales, Finance, Marketing<br/>browser]
        EXT[Dealer DMS / partners<br/>REST]
    end

    subgraph ONPREM[On-premise: plant data centre]
        direction TB
        O1[Odoo 18 server<br/>Python 3.12 + Werkzeug]
        O2[(PostgreSQL 16)]
        O3[automotive_mfg module]
        O1 --- O2
        O1 --- O3
        SJ[Hybrid sync job<br/>cron / systemd timer]
    end

    subgraph CLOUD[Cloud: Odoo.sh]
        direction TB
        C1[Odoo 18 server]
        C2[(PostgreSQL)]
        C3[automotive_mfg module]
        C1 --- C2
        C1 --- C3
    end

    U1 --> O1
    U2 --> C1
    EXT -->|HTTPS REST + API key| C1
    SJ -->|XML-RPC read| O1
    SJ -->|XML-RPC upsert / read demand| C1
```

## 4.3 Odoo framework concepts used

| Concept | Where it's used |
|---|---|
| **Models (ORM)**: `models.Model`, `_inherit` | New models (quality inspection, deployment map, integration log, plant status); extensions of `product.template`, `mrp.production`, `res.company` |
| **Computed fields** | Pass rate, failed checks, margin, VIN count, inspection count |
| **Method overrides** | `mrp.production.button_mark_done` (auto-creates the inspection), `_prepare_stock_lot_values` (VIN) |
| **Sequences** (`ir.sequence`) | VIN `WAPX1MFG0TS######`, inspection `EOL/%(year)s/####` |
| **Views**: list, form, kanban, pivot, graph, search; view inheritance with XPath | Every custom screen and the automotive tabs on product, MO and company |
| **Mail thread / activities** | Chatter and audit trail on inspections |
| **HTTP controllers** | REST API `/api/v1/automotive/...` with `auth='bearer'` |
| **Post-init hook** | Loads the demo dataset by running real business transactions |
| **Multi-company** | Company-dependent costs, per-company warehouses, journals and pricelists |

## 4.4 Odoo apps (modules) installed

`mrp`, `mrp_account`, `maintenance`, `stock`, `purchase`, `purchase_stock`, `purchase_mrp`,
`sale_management`, `sale_stock`, `sale_mrp`, `account`, `crm`, `sale_crm`, `mass_mailing`,
`mass_mailing_crm`, `mass_mailing_sale`, plus their dependencies (`product`, `uom`, `utm`, `mail`, …),
and the custom **`automotive_mfg`**.

## 4.5 Custom module structure

```
custom_addons/automotive_mfg/
├── __manifest__.py            # metadata, dependencies, data files
├── controllers/api.py         # REST API (dealer systems)
├── models/
│   ├── product.py             # vehicle / part attributes, margin, VIN count
│   ├── mrp_production.py      # VIN generation, auto EOL inspection, smart button
│   ├── quality_inspection.py  # EOL inspection + checklist lines
│   ├── enterprise.py          # company role/region, hybrid deployment map
│   └── integration.py         # integration log, synced plant vehicle status
├── views/                     # XML views, actions, menus
├── data/sequences.xml         # VIN & inspection numbering
├── security/ir.model.access.csv
├── hooks/demo_setup.py        # demo data: runs every workflow end to end
└── static/description/icon.png
```

## 4.6 Environments

| Environment | Hosting | Purpose |
|---|---|---|
| Local / demo (this repo) | macOS, Homebrew PostgreSQL, Python venv | Development and the university demo; plays the on-premise plant node |
| On-premise plant (target) | Ubuntu 24.04 LTS, Odoo 18, PostgreSQL 16, nginx (TLS), systemd | Production and Quality at the plant |
| Cloud (target) | Odoo.sh (EU region), staging + production branches from GitHub | Sales, Finance, Marketing for all entities |
