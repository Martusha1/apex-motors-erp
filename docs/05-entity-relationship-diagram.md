# 5. Entity Relationship Diagram

Two views of the data model:

1. **Core ERD**: business entities only, for presentations.
2. **Full ERD**: actual Odoo models (table names), key fields, and the custom fields and
   models added by `automotive_mfg` (marked `CUSTOM`).

Rendered images: [`diagrams/erd-core.png`](diagrams/erd-core.png),
[`diagrams/erd-full.png`](diagrams/erd-full.png) (high resolution) and
[`diagrams/erd-full.svg`](diagrams/erd-full.svg) (vector).
Mermaid sources: [`diagrams/erd-core.mmd`](diagrams/erd-core.mmd), [`diagrams/erd-full.mmd`](diagrams/erd-full.mmd).

## 5.1 Core ERD (business view)

![Core ERD](diagrams/erd-core.png)

## 5.2 Full ERD (Odoo models)

![Full ERD](diagrams/erd-full.png)

## 5.3 Custom entities (added by this project)

| Model (table) | Purpose | Key relationships |
|---|---|---|
| `automotive.quality.inspection` | End-of-line inspection of one vehicle | → `mrp.production` (MO), → `stock.lot` (VIN), → `product.product`, → `res.users` (inspector), 1–n checkpoints |
| `automotive.quality.check.line` | One checkpoint (category, result, measurement) | n–1 inspection (cascade delete) |
| `automotive.deployment.function` | Hybrid deployment map: function × entity × hosting | n–1 `res.company` |
| `automotive.integration.log` | Audit trail of every inbound/outbound integration message | Logical link to the order or batch reference |
| `automotive.plant.vehicle.status` | Cloud-side replica of plant VIN status (filled by the sync job) | Logical link to `stock.lot` by VIN; unique (vin, plant) |

## 5.4 Custom fields on standard entities

| Model | Fields |
|---|---|
| `product.template` | `auto_part_type`, `auto_system`, `oem_part_number`, `vehicle_segment`, `fuel_type`, `engine_power_kw`, `model_year`, computed `vin_count`, `unit_margin`, `margin_percent` |
| `mrp.production` | `inspection_ids`, computed `inspection_count`, `is_vehicle` |
| `res.company` | `auto_entity_role`, `auto_region`, `deployment_function_ids` |

## 5.5 Key cardinalities explained

- A **vehicle model** has exactly one active **BOM**. A BOM has many **component lines** and
  many **operations**, and each operation runs on one **production line** (work centre).
- BOMs are **multi-level**: a component of the vehicle BOM (e.g. *Painted Body*) has its own BOM
  (*Body-in-White* + paint), which in turn has a BOM (steel, aluminium, welding).
- One **manufacturing order** for a vehicle produces exactly one **VIN** (`stock.lot`, serial
  tracking), and that VIN gets one **EOL inspection** with 12 **checkpoints**.
- A **sale order** has many lines. Each delivery moves specific **VINs** (stock move lines)
  and each invoice can be settled by one or more **payments**.
- Every transactional record belongs to one **company** (legal entity), which is how the
  global multi-company setup keeps books, stock and pricing separate.
