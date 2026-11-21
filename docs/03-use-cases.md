# 3. Use Cases

## 3.1 Actors

| Actor | Function | Typical Odoo access |
|---|---|---|
| Production Planner | Production | Manufacturing manager |
| Line Supervisor | Production | Manufacturing user |
| Maintenance Technician | Production | Maintenance user |
| Quality Inspector | Quality | Manufacturing user (EOL Inspections) |
| Buyer | Inventory | Purchase user, Inventory user |
| Warehouse Operator | Inventory | Inventory user |
| Sales Manager | Sales | Sales manager |
| Accountant | Finance | Invoicing / Billing |
| Financial Controller | Finance | Billing administrator |
| Marketing Manager | Marketing | CRM, Email Marketing |
| Group Controller | Enterprise | Multi-company administrator |
| Dealer Management System | External system | API user (bearer token) |
| Hybrid Sync Job | External system | Integration user (XML-RPC) |

## 3.2 Use case diagram

```mermaid
flowchart LR
    subgraph Actors
        PP([Production Planner])
        QI([Quality Inspector])
        BU([Buyer])
        SM([Sales Manager])
        AC([Accountant / Controller])
        MM([Marketing Manager])
        GC([Group Controller])
        MT([Maintenance Tech])
        DMS{{Dealer System}}
        SYNC{{Hybrid Sync Job}}
    end
    subgraph ERP[Apex Motors ERP]
        UC1(UC-01 Plan & build vehicles)
        UC2(UC-02 EOL quality inspection)
        UC3(UC-03 Replenish parts)
        UC4(UC-04 Dealer order to delivery)
        UC5(UC-05 Invoice & collect)
        UC6(UC-06 Cost & margin analysis)
        UC7(UC-07 Campaign to opportunity)
        UC8(UC-08 Inter-company supply)
        UC9(UC-09 Order via DMS API)
        UC10(UC-10 Plant-cloud sync)
        UC11(UC-11 Maintain line equipment)
    end
    PP --> UC1
    QI --> UC2
    BU --> UC3
    SM --> UC4
    AC --> UC5
    AC --> UC6
    MM --> UC7
    GC --> UC8
    DMS --> UC9
    SYNC --> UC10
    MT --> UC11
    UC1 -. include .-> UC2
    UC4 -. include .-> UC5
    UC9 -. extend .-> UC4
```

## 3.3 Use case specifications

### UC-01 Plan and build vehicles
| | |
|---|---|
| **Actor** | Production Planner, Line Supervisor |
| **Trigger** | A confirmed dealer order or a stock target for a vehicle model |
| **Preconditions** | The vehicle has a BOM and routing; components are in stock or on order |
| **Main flow** | 1. Planner creates MOs for sub-assemblies (Body-in-White → Painted Body, Powertrain) and the vehicle. 2. Confirms them, and the system reserves components. 3. Supervisor starts work orders on each line (Press → Body → Paint → Powertrain → Final Assembly → EOL). 4. On **Produce**, the system generates a **17-char VIN**, consumes components and posts stock. |
| **Alternative flow** | Components are short: the MO stays *Waiting* and the Replenishment screen proposes a PO (UC-03) |
| **Postconditions** | Vehicle in stock under its VIN; an EOL inspection created automatically (UC-02); WIP cost posted |
| **Demo** | WH/MO/00001–00013 done; one Sedan in progress; two SUVs waiting for HV batteries |

### UC-02 Perform end-of-line quality inspection
| | |
|---|---|
| **Actor** | Quality Inspector |
| **Trigger** | A vehicle MO is marked done |
| **Main flow** | 1. Inspector opens the inspection (from **Quality → EOL Inspections** or the MO's smart button). 2. *Start Inspection*. 3. Records the result and measurement for each of the 12 checkpoints (body gaps, paint thickness, electrical, OBD scan, brakes, water test, road test…). 4. *Validate*. |
| **Business rule** | Validation is blocked while any checkpoint is *Pending*. A single *Fail* makes the whole inspection **Failed** |
| **Postconditions** | *Passed* → vehicle released for delivery; *Failed* → quality hold and rework |
| **Demo** | EOL/2026/0005 failed (water leak at rear door seal) |

### UC-03 Replenish parts from suppliers
| | |
|---|---|
| **Actor** | Buyer, Warehouse Operator |
| **Trigger** | Stock below the reorder rule minimum, or an MO short of components |
| **Main flow** | 1. Buyer opens **Inventory → Replenishment** and orders the suggested quantities. 2. The system creates RFQs per vendor, using the vendor price lists. 3. Buyer confirms the PO. 4. Warehouse receives the goods. 5. Accountant posts the vendor bill and pays it (UC-05). |
| **Postconditions** | Stock increased; vendor bill posted against the PO |

### UC-04 Dealer order to delivery
| | |
|---|---|
| **Actor** | Sales Manager, Warehouse Operator |
| **Main flow** | 1. Create a quotation for the dealer (manually or from a CRM opportunity, UC-07). 2. Confirm it, which creates a delivery order. 3. Warehouse delivers specific **quality-passed VINs**. 4. Invoice is created from the delivered quantity. |
| **Business rule** | Only VINs with a *Passed* inspection are delivered |
| **Postconditions** | Vehicle ownership moves to the dealer; invoice ready |

### UC-05 Invoice and collect payment
| | |
|---|---|
| **Actor** | Accountant |
| **Main flow** | 1. Create the invoice from the delivered sales order. 2. Post it. 3. Register the payment when the dealer pays. The same process applies to vendor bills and supplier payments. |
| **Postconditions** | Receivable / payable reconciled; payment status *Paid* |

### UC-06 Analyse vehicle cost and margin
| | |
|---|---|
| **Actor** | Financial Controller |
| **Main flow** | 1. Open **Finance → Vehicle Cost & Margin**. 2. *Recompute Cost* rolls up component costs and work-centre time through every BOM level. 3. Compare manufacturing cost to dealer price and margin. |
| **Demo result** | Sedan S1: cost ≈ €21.5k, margin 22.8 %. SUV X3: cost ≈ €30.8k, margin 19.9 % |

### UC-07 Campaign to opportunity
| | |
|---|---|
| **Actor** | Marketing Manager, Sales Manager |
| **Main flow** | 1. Create a campaign (e.g. *SUV X3 Hybrid Launch 2026*). 2. Send an email campaign to a mailing list. 3. Leads arrive tagged with campaign, source and medium. 4. Qualify the lead into an opportunity and move it through the pipeline. 5. Create a quotation from the opportunity, linked back to the campaign. |
| **Postconditions** | Campaign → revenue is traceable |

### UC-08 Inter-company vehicle supply
| | |
|---|---|
| **Actor** | Group Controller |
| **Main flow** | 1. Apex NA raises a USD purchase order to the EU plant. 2. The EU plant records the matching sales order in EUR, delivers a passed VIN and invoices the subsidiary. 3. Each entity books the transaction in its own currency. |

### UC-09 Dealer order via DMS API
| | |
|---|---|
| **Actor** | External Dealer Management System |
| **Main flow** | 1. The DMS authenticates with an Odoo API key (bearer token). 2. `GET /models` returns the catalogue and availability. 3. `POST /dealer-orders` creates a quotation. 4. `GET /vehicles/<VIN>` tracks build, quality and delivery status. |
| **Exceptions** | 401 invalid key · 404 unknown VIN · 422 unknown dealer or model |
| **Postconditions** | A quotation in Sales and an entry in the Integration Log |

### UC-10 Hybrid plant–cloud synchronisation
| | |
|---|---|
| **Actor** | Hybrid Sync Job (scheduled) |
| **Main flow** | 1. Read VINs, build dates, inspection results and delivery status from the on-premise plant. 2. Upsert them into the cloud (`automotive.plant.vehicle.status`). 3. Read open dealer order lines from the cloud. 4. Log them at the plant as a demand signal. |
| **Business rule** | Idempotent: running it again updates rows and never duplicates them |

### UC-11 Maintain production line equipment
| | |
|---|---|
| **Actor** | Maintenance Technician |
| **Main flow** | Recurring preventive requests (every 3 months) per asset. Corrective requests are raised on breakdowns (e.g. a welding robot electrode alarm) and handled on the maintenance kanban. |
