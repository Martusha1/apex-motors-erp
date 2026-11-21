# 1. Project Overview

## 1.1 Summary

**Apex Motors ERP** is an Enterprise Resource Planning system for a fictional global car
manufacturer, built on **Odoo 18 Community** for the university project
*"Automotive Manufacturing"*. It covers the full order-to-cash and plan-to-produce cycle of
a vehicle maker: designing a vehicle's bill of materials, buying parts, building cars on
production lines, inspecting every car, selling to dealers, invoicing and collecting, and
generating demand through marketing.

## 1.2 The company (case scenario)

| | |
|---|---|
| Company | Apex Motors Group (fictional) |
| Industry | Automotive OEM, discrete manufacturing |
| Products | **Apex Sedan S1** 1.5T Petrol (€27,900), **Apex SUV X3** Hybrid (€38,500) |
| Footprint | HQ & assembly plant in Plovdiv (EU), sales subsidiaries in North America and Asia-Pacific |
| Customers | Franchised dealers, fleet & leasing companies |
| Suppliers | 10 tier-1/raw material suppliers across 8 countries |

## 1.3 Problem statement

A car maker coordinates thousands of parts, several production lines, strict quality rules and a
global dealer network. With separate tools for each department, the company:

- can't see which vehicle (VIN) was built from which parts, on which line, and whether it passed quality
- can't tell sales which cars are available to promise
- doesn't know the true manufacturing cost and margin per model
- can't consolidate finances across entities, currencies and countries
- can't tie marketing campaigns to the sales they generate

## 1.4 Objectives

1. One integrated ERP covering six functions: **Production, Quality, Inventory, Sales,
   Finance, Marketing**.
2. Automotive-specific (vertical) features: multi-level BOMs, production lines, VIN serialisation,
   end-of-line (EOL) quality inspection, cost roll-up.
3. Support a **global enterprise**: multiple legal entities, currencies and regions.
4. A **hybrid deployment**: plant-critical functions on-premise, corporate functions in the cloud,
   kept in sync through integrations.
5. Open integration points (REST API, XML-RPC) for dealers and partner systems.

## 1.5 Scope

**In scope:** the six functions above, maintenance of production equipment, multi-company setup,
REST API for dealer systems, the plant–cloud sync job, and demo data that walks every process.

**Out of scope (documented as future work):** HR and payroll, product lifecycle management (PLM/CAD),
shop-floor machine connectivity (PLC/IoT), warranty and after-sales service, supplier EDI messages,
a production cloud deployment.

## 1.6 Deliverables

| Deliverable | Location |
|---|---|
| Working ERP (Odoo 18 + custom module) | `custom_addons/automotive_mfg/` |
| ERP classification & functional scope | [02-erp-classification-and-scope.md](02-erp-classification-and-scope.md) |
| Use cases | [03-use-cases.md](03-use-cases.md) |
| Tech stack | [04-tech-stack.md](04-tech-stack.md) |
| Entity relationship diagram | [05-entity-relationship-diagram.md](05-entity-relationship-diagram.md) |
| Integrations | [06-integrations.md](06-integrations.md) |
| User guide (per workflow) | [07-user-guide.md](07-user-guide.md) |
| Installation & operations | [08-installation.md](08-installation.md) |
| Presentation | `presentation/Apex_Motors_ERP.pptx` |

## 1.7 Results at a glance (demo dataset)

| Metric | Value |
|---|---|
| Legal entities / currencies | 3 / 3 (EUR, USD, SGD) |
| Vehicle models / sub-assemblies / purchased parts | 2 / 6 / 22 |
| Production lines (work centres) | 6 |
| Manufacturing orders | 17 (13 done, 1 in progress, 3 waiting for parts) |
| Vehicles built (VINs) / EOL inspections | 7 / 7 (5 passed, 1 failed, 1 pending) |
| Dealer orders / purchase orders | 7 / 6 |
| Gross margin: Sedan S1 / SUV X3 | 22.8 % / 19.9 % |
| Campaigns / leads & opportunities | 3 / 10 |
| Custom data models | 6 |
| REST endpoints | 4 |
