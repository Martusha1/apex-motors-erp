# Apex Motors ERP: Automotive Manufacturing on Odoo 18

A **function-level, vertical ERP for a global car manufacturer** with a **hybrid
(on-premise + cloud) deployment**, built on **Odoo 18 Community** for the university project
*Automotive Manufacturing*.

![Odoo](https://img.shields.io/badge/Odoo-18.0%20Community-714B67)
![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1)
![License](https://img.shields.io/badge/License-LGPL--3-green)

| Functions | Production · Quality · Inventory · Sales · Finance · Marketing |
|---|---|
| Industry vertical | Automotive OEM: multi-level vehicle BOMs, production lines, VIN tracking, end-of-line quality |
| Enterprise | 3 legal entities (EU HQ & plant, North America, Asia-Pacific) · EUR / USD / SGD |
| Deployment | Hybrid: plant functions on-premise, corporate functions in the cloud |
| Integrations | REST API for dealer systems · XML-RPC plant ↔ cloud sync · integration log |

## Quick start

```bash
git clone https://github.com/Martusha1/apex-motors-erp.git
cd apex-motors-erp
./setup.sh       # PostgreSQL 16, Python 3.12, Odoo 18 source, virtualenv
./reinstall.sh   # database "apex_motors" + module + demo data
./start.sh       # open http://localhost:8069 - admin / admin - then the "Automotive" app
```

Details: [docs/08-installation.md](docs/08-installation.md)

## Documentation

| # | Document |
|---|---|
| 1 | [Project overview](docs/01-project-overview.md) |
| 2 | [ERP classification & functional scope](docs/02-erp-classification-and-scope.md) |
| 3 | [Use cases](docs/03-use-cases.md) |
| 4 | [Tech stack & architecture](docs/04-tech-stack.md) |
| 5 | [Entity relationship diagram](docs/05-entity-relationship-diagram.md) |
| 6 | [Integrations](docs/06-integrations.md) |
| 7 | [User guide (per workflow) & demo script](docs/07-user-guide.md) |
| 8 | [Installation & operations](docs/08-installation.md) |
| – | Presentation: [presentation/Apex_Motors_ERP.pptx](presentation/Apex_Motors_ERP.pptx) |

## Repository layout

```
├── custom_addons/automotive_mfg/   # the custom Odoo module (models, views, REST API, demo data)
├── integrations/
│   ├── hybrid_sync/                # plant <-> cloud sync job (XML-RPC)
│   └── dealer_api/                 # example dealer-system REST client
├── docs/                           # documentation + diagrams (ERD as Mermaid / PNG / SVG)
├── presentation/                   # PowerPoint deck
├── setup.sh · reinstall.sh · start.sh
└── odoo.conf.example
```

## Core data model

![Core ERD](docs/diagrams/erd-core.png)

## Disclaimer

University project. *Apex Motors* and every company, person and figure in the demo data are fictional.
Odoo is a trademark of Odoo S.A. This project uses the open-source Odoo Community edition (LGPL-3).
