# Retail Management Database — SQL Fundamentals Project

A complete **database-course portfolio project** for a multi-branch retail business, built with conceptual EERD design, relational mapping, and Microsoft SQL Server.

![Status](https://img.shields.io/badge/status-fundamentals%20complete-blue)
![Database](https://img.shields.io/badge/database-SQL%20Server-CC2927)
![Tables](https://img.shields.io/badge/tables-45-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## Project scope

This edition intentionally stays within **Database Fundamentals / beginner-to-intermediate SQL**. It does not include Views, Stored Procedures, Triggers, Functions, Cursors, or advanced analytics. The goal is to make every included script understandable and explainable as a course project.

The database models branches, departments and employees; customers and loyalty; products, categories and bundles; suppliers, agreements and audits; warehouses and stock; sales orders, payments and split shipments; purchasing; reviews; promotions; and employee training.

## What it demonstrates

- Conceptual EERD → relational schema → SQL Server implementation
- 45 relational tables with primary keys, identity columns, unique constraints, defaults, and nullability rules
- 58 foreign keys and 70 CHECK constraints
- Weak entities, subtype tables, composite keys, bridge tables, recursive relationships, and one-to-many / many-to-many modeling
- Sample data for a realistic retail workflow: 3 branches, 30 employees, 30 customers, 37 products, and 160 orders with payment, shipment, and stock-reservation records
- 60 beginner/intermediate practice queries (plus 6 verification queries and 4 DML examples) covering SELECT, filtering, sorting, CASE, joins, self-joins, aggregation, GROUP BY, HAVING, subqueries, set operators, and safe DML examples
- Verification queries that check sample data and selected business-rule consistency

## Design diagrams

The full conceptual EERD is [`diagrams/Retail_ERD.drawio`](diagrams/Retail_ERD.drawio). Open it in [draw.io](https://app.diagrams.net) to zoom and inspect the model. The relational schema is [`diagrams/schema.dbml`](diagrams/schema.dbml), viewable at [dbdiagram.io](https://dbdiagram.io).

### Conceptual EERD by domain

Click an image to open it at full size.

| | |
|---|---|
| [![Organization & Employees](docs/images/eerd_01_organization_employees.png)](docs/images/eerd_01_organization_employees.png) | [![Customers & Loyalty](docs/images/eerd_02_customers_loyalty.png)](docs/images/eerd_02_customers_loyalty.png) |
| [![Products, Suppliers & Audit](docs/images/eerd_03_products_suppliers_audit.png)](docs/images/eerd_03_products_suppliers_audit.png) | [![Inventory & Sales](docs/images/eerd_04_inventory_sales.png)](docs/images/eerd_04_inventory_sales.png) |
| [![Payments & Shipping](docs/images/eerd_05_payments_shipping.png)](docs/images/eerd_05_payments_shipping.png) | [![Purchasing & Reviews](docs/images/eerd_06_purchasing_reviews.png)](docs/images/eerd_06_purchasing_reviews.png) |
| [![Promotions & Training](docs/images/eerd_07_promotions_training.png)](docs/images/eerd_07_promotions_training.png) | |

### Relational diagrams by domain

The relational design is split into seven readable domains (Mermaid, rendered by GitHub):

| # | Domain | Tables | Diagram |
|---|---|---:|---|
| 1 | Organization & Employees | 11 | [View](docs/erd/01_organization_employees.md) |
| 2 | Customers & Loyalty | 6 | [View](docs/erd/02_customers_loyalty.md) |
| 3 | Products, Suppliers & Audit | 7 | [View](docs/erd/03_products_suppliers_audit.md) |
| 4 | Inventory & Sales | 5 | [View](docs/erd/04_inventory_sales.md) |
| 5 | Payments & Shipping | 8 | [View](docs/erd/05_payments_shipping.md) |
| 6 | Purchasing & Reviews | 3 | [View](docs/erd/06_purchasing_reviews.md) |
| 7 | Promotions & Training | 5 | [View](docs/erd/07_promotions_training.md) |

## Repository structure

```text
├── diagrams/
│   ├── Retail_ERD.drawio       # conceptual EERD and design-rules page
│   ├── schema.dbml             # relational schema
│   └── archive/                # original diagram/schema versions
├── docs/
│   ├── erd/                    # domain-wise Mermaid ER diagrams
│   ├── images/                 # conceptual EERD exported per domain
│   ├── schema_review.md        # ERD-to-schema consistency review
│   ├── design_decisions.md     # modeling choices and assumptions
│   ├── normalization.md        # 1NF / 2NF / 3NF review and deliberate exceptions
│   ├── sample_query_results.md # example output of key queries
│   └── data_dictionary.md      # table/column/key reference
├── scripts/                    # generators for DDL, seed data and docs
└── sql/
    ├── 01_schema/               # database + CREATE TABLE
    ├── 02_constraints/          # FOREIGN KEY + CHECK constraints
    ├── 03_seed_data/            # sample data
    ├── 04_queries/              # practice and verification queries
    ├── run_all.sql              # SSMS SQLCMD-mode runner
    └── run_all.ps1              # PowerShell/sqlcmd runner
```

## Setup — Microsoft SQL Server

Recommended: SQL Server 2019+ (Developer or Express) and SQL Server Management Studio (SSMS).

### Option A: run the full setup script

1. Download/clone the repository and open the `sql` folder in PowerShell.
2. Run `./run_all.ps1 -Server "localhost"` (or use `./run_all.ps1 -Server ".\SQLEXPRESS"` for a named Express instance).
3. The script runs database creation, table creation, foreign keys, CHECK constraints, and sample-data loading in order.
4. In SSMS, open and run `04_queries/001_verify_load.sql`. The consistency checks labeled “expect 0 rows” should return no rows.
5. Explore query files `002` through `006` in order.

### Option B: run from SSMS

Open `sql/run_all.sql`, enable **Query → SQLCMD Mode**, set `SqlFolder` at the top to the full path of the `sql` folder, then execute. If you prefer not to use SQLCMD mode, execute the five scripts referenced in `run_all.sql` in the listed order.

> **Important:** `001_create_database.sql` drops and recreates `RetailDB` if it already exists. Do not run the setup script against a database containing data you want to keep.

## Suggested learning path

1. Read the EERD and the design decisions.
2. Inspect `diagrams/schema.dbml` and compare it with the table creation script.
3. Build the database using the setup instructions.
4. Run the verification queries.
5. Practice SELECT and filtering, then joins, aggregation, subqueries/set operators, and finally the DML examples.
6. Use `docs/data_dictionary.md` when you need to understand a column or relationship.
7. See `docs/normalization.md` for the normal-form analysis and `docs/sample_query_results.md` for example output.

## Scope notes / known limitations

- The project uses ordinary tables, keys, and CHECK constraints; it does not automate cross-table business workflows with advanced SQL objects.
- Some multi-row business rules (such as every employee/customer having exactly one subtype, order totals matching line totals, or reserved stock matching reservation rows) are demonstrated by the provided seed data and verification queries. The fundamentals-only database does not guarantee those rules remain true after arbitrary manual edits.
- `Subtotal` and `Total` are stored transaction values; the sample data follows the documented calculation policy.
- The schema review and design-decision documents explain the modeling assumptions and constraints.

## Regenerating project artifacts

From the repository root:

```bash
python scripts/generate_ddl.py
python scripts/generate_seed_data.py
python scripts/generate_docs.py
```

The generator scripts write the core SQL and documentation files. Review generated changes before committing them.

## License

MIT — see [`LICENSE`](LICENSE).
