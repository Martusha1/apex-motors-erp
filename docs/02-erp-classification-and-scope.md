# 2. ERP Classification and Functional Scope

## 2.1 Classification

| Dimension | Classification | Rationale |
|---|---|---|
| **Industry focus** | **Vertical ERP** (automotive / discrete manufacturing) | A horizontal ERP core (Odoo) extended with automotive data and processes: vehicle attributes, VINs, multi-level vehicle BOMs, production lines, end-of-line inspection |
| **Functional structure** | **Function-level ERP** | Organised by business function (Production, Quality, Inventory, Sales, Finance, Marketing). Each function maps to a set of Odoo apps that share one database, so data entered once flows to every function |
| **Deployment model** | **Hybrid** | Plant functions (Production, Quality, plant Inventory) run **on-premise**; corporate functions (Sales, Finance, Marketing) run in the **cloud** (Odoo.sh). The two sides sync through XML-RPC |
| **Enterprise scale** | **Global / multinational** | 3 legal entities in 3 regions, multi-currency, inter-company trade, group consolidation |
| **Architecture** | Modular, integrated, single data model | One PostgreSQL schema per instance and one ORM. Modules can be installed per function |
| **Licensing** | Open source (LGPL-3), Community edition | No licence cost. Enterprise-only features are replaced by custom code (see 2.5) |
| **Production strategy supported** | Make-to-stock + make-to-order (mixed-model assembly) | Reorder rules for parts; dealer orders drive vehicle MOs |
| **ERP tier** | Tier II (mid-market) platform used at group scale | Comparable in scope to SAP Business One / Microsoft Dynamics 365 Business Central |

### Why a hybrid, function-level vertical ERP?

- **Vertical:** generic ERPs don't know what a VIN, a body-in-white or an end-of-line test is.
  Industry features cut customisation in day-to-day use and match how automotive staff work.
- **Function-level:** each department owns its function and its data, but they all share one
  data model. A dealer order raises demand for the plant, finished vehicles become sales stock,
  and deliveries produce invoices.
- **Hybrid:** the assembly line must not stop if the internet link fails, and shop-floor
  terminals need low latency, so those functions stay in the plant. Sales, finance and marketing
  need global access, elastic hosting and central consolidation, so they belong in the cloud.

## 2.2 Hybrid deployment matrix

| Function | HQ & Plant (EU) | North America | Asia-Pacific | Data flow |
|---|---|---|---|---|
| Production | **On-premise** | – | – | Sync up (VINs, output) every 15 min |
| Quality | **On-premise** | – | – | Sync up (inspection results) every 15 min |
| Inventory | **On-premise** | Cloud (distribution centre) | Cloud (distribution centre) | Bi-directional, every 5 min |
| Sales | Cloud | Cloud | Cloud | Sync down (confirmed orders → plant) |
| Finance | Cloud | Cloud | Cloud | System of record, nightly consolidation |
| Marketing | Cloud | Cloud | Cloud | System of record |

The matrix is stored in the ERP itself: **Automotive → Enterprise → Hybrid Deployment Map**
(model `automotive.deployment.function`).

## 2.3 Functional scope

| Function | Odoo apps used | Custom automotive extensions | Key processes |
|---|---|---|---|
| **Production** | Manufacturing (MRP), Maintenance | Vehicle/part classification, 3-level vehicle BOMs, 6 production lines, VIN sequence, deployment & cost views | BOM & routing management, MO planning, work orders, sub-assembly → vehicle build, preventive/corrective maintenance |
| **Quality** | – (Odoo Quality is Enterprise-only) | **EOL Inspection module**: 12-point checklist, pass/fail workflow, automatic creation on every vehicle MO, smart button on MO | End-of-line inspection, quality hold, release for delivery |
| **Inventory** | Inventory, Purchase | Parts & sub-assemblies views by vehicle system, VIN registry | Supplier management, RFQ → PO → receipt, reorder rules, VIN-tracked deliveries, multi-warehouse |
| **Sales** | Sales | Dealer order REST API | Quotation → order → delivery → invoice, dealer & fleet customers, inter-company sales |
| **Finance** | Invoicing (account), MRP Accounting | **Vehicle Cost & Margin** analysis | Customer invoices, vendor bills, payments, BOM cost roll-up, multi-currency, per-entity books |
| **Marketing** | CRM, Email Marketing, UTM | Automotive lead tags & campaigns (data) | Campaign → lead → opportunity → quotation, mailing lists, newsletters |
| **Enterprise (cross-function)** | Multi-company | Entity role & region, deployment map, integration log, synced plant status | Inter-company supply, hybrid sync, API audit trail |

## 2.4 Process coverage (end to end)

```mermaid
flowchart LR
    M[Marketing<br/>campaign → lead] --> S[Sales<br/>dealer order]
    S --> P[Production<br/>MO → work orders → VIN]
    I[Inventory<br/>reorder → PO → receipt] --> P
    P --> Q[Quality<br/>EOL inspection]
    Q -->|passed| D[Inventory<br/>VIN delivery]
    Q -->|failed| R[Rework / hold]
    D --> F[Finance<br/>invoice → payment]
    I --> F2[Finance<br/>vendor bill → payment]
    F --> C[Finance<br/>cost & margin]
```

## 2.5 Community vs Enterprise: gaps and how they were closed

| Need | Odoo Enterprise feature | This project |
|---|---|---|
| Quality checks | Quality app | Custom `automotive.quality.inspection` module |
| Inter-company SO/PO automation | Inter-company rules | Matching SO (EU plant) and PO (NA subsidiary) in the demo flow |
| Full accounting reports & consolidation | Accounting app | Community invoicing per entity; consolidation described in the hybrid design |
| Shop-floor tablet UI | MRP Shop Floor | Standard work-order screens |
| Engineering change orders | PLM | Out of scope |
