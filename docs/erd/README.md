# Entity-Relationship Diagrams by Domain

The schema is split into seven domains so every diagram stays readable. Tables from other domains appear as compact boxes (primary key only) wherever a foreign key crosses a domain boundary. Diagrams are generated from [`schema.dbml`](../../diagrams/schema.dbml) with `python scripts/generate_docs.py`; GitHub renders them automatically.

**Notation:** `||` exactly one, `|o` zero or one, `o{` zero or many. `PK` primary key, `FK` foreign key, `UK` unique.

## Domain map

```mermaid
flowchart LR
    D1["Organization & Employees<br/>11 tables"]
    D2["Customers & Loyalty<br/>6 tables"]
    D3["Products, Suppliers & Audit<br/>7 tables"]
    D4["Inventory & Sales<br/>5 tables"]
    D5["Payments & Shipping<br/>8 tables"]
    D6["Purchasing & Reviews<br/>3 tables"]
    D7["Promotions & Training<br/>5 tables"]
    D3 -->|1 FK| D1
    D4 -->|1 FK| D2
    D4 -->|3 FK| D1
    D4 -->|2 FK| D3
    D5 -->|3 FK| D4
    D6 -->|3 FK| D3
    D6 -->|1 FK| D1
    D6 -->|1 FK| D4
    D6 -->|1 FK| D2
    D7 -->|1 FK| D3
    D7 -->|2 FK| D1
```

*Arrows point from the domain that holds the foreign key to the domain it references.*

## Domains

| # | Domain | Tables | Diagram |
|---|---|---|---|
| 1 | Organization & Employees | 11 | [01_organization_employees.md](01_organization_employees.md) |
| 2 | Customers & Loyalty | 6 | [02_customers_loyalty.md](02_customers_loyalty.md) |
| 3 | Products, Suppliers & Audit | 7 | [03_products_suppliers_audit.md](03_products_suppliers_audit.md) |
| 4 | Inventory & Sales | 5 | [04_inventory_sales.md](04_inventory_sales.md) |
| 5 | Payments & Shipping | 8 | [05_payments_shipping.md](05_payments_shipping.md) |
| 6 | Purchasing & Reviews | 3 | [06_purchasing_reviews.md](06_purchasing_reviews.md) |
| 7 | Promotions & Training | 5 | [07_promotions_training.md](07_promotions_training.md) |
