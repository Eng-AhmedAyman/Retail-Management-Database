# SQL Scripts — Fundamentals Edition

Target platform: **Microsoft SQL Server 2019 or later**.

This repository intentionally contains no Views, Stored Procedures, Triggers, Functions, Cursors, or advanced analytics. The core scripts use the database fundamentals topics needed to understand and present this project.

## Script order

| Step | File | Purpose |
|---|---|---|
| 1 | `01_schema/001_create_database.sql` | Creates `RetailDB` |
| 2 | `01_schema/002_create_tables.sql` | 45 tables, primary keys, unique constraints, identity/default/nullability |
| 3 | `02_constraints/001_foreign_keys.sql` | 58 foreign-key relationships |
| 4 | `02_constraints/002_check_constraints.sql` | 70 value and date-range checks |
| 5 | `03_seed_data/001_seed_data.sql` | Inserts realistic sample records |
| 6 | `04_queries/001_verify_load.sql` | Checks row counts and selected consistency rules |
| 7 | `04_queries/002_select_basics.sql` | Filtering, sorting, TOP, DISTINCT, LIKE, BETWEEN, IN, CASE, string/date functions |
| 8 | `04_queries/003_joins.sql` | INNER/LEFT/CROSS joins, self-joins, composite keys, subtype tables |
| 9 | `04_queries/004_aggregation.sql` | COUNT, SUM, AVG, MIN, MAX, GROUP BY, HAVING |
| 10 | `04_queries/005_subqueries_and_sets.sql` | Scalar, IN, EXISTS, correlated/derived subqueries, UNION, INTERSECT, EXCEPT |
| 11 | `04_queries/006_dml_examples.sql` | INSERT, UPDATE, DELETE in a rolled-back transaction and constraint examples |

## Build

- **PowerShell:** `./run_all.ps1 -Server "localhost"` (or `./run_all.ps1 -Server ".\SQLEXPRESS"`)
- **SSMS:** open `run_all.sql`, enable **Query → SQLCMD Mode**, set `SqlFolder` at the top to the full path of this folder, execute.
- **Manually:** run the five files included by `run_all.sql`, in order.

After the build, run `04_queries/001_verify_load.sql`. Its consistency queries marked “expect 0 rows” should return no rows for the provided sample data.

## Beginner-scope limitation

Keys and CHECK constraints protect row-level rules and relationships. Rules that depend on calculations across multiple rows/tables—such as order header totals matching all order lines or reservation totals matching inventory—are checked by the verification queries and respected by the sample data, but are not automatically enforced after arbitrary manual changes. That is intentional for this fundamentals edition.
