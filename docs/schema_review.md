# ERD ↔ Schema Consistency Review

**Scope:** `Retail_ERD.drawio` (conceptual EERD + design-rules page) compared against `schema.dbml` (logical relational schema).

**Verdict:** the final ERD and schema describe the same system. All 44 tables of the original schema map to ERD entities, relationship types or multivalued attributes, and every ERD relationship has a matching foreign key. Six design details were refined between the draft versions so both artifacts agree, and five open design questions were resolved (§2 and §4).

## 1. Coverage check

| ERD construct | Relational mapping | Status |
|---|---|---|
| Strong entities (Employee, Branch, Customer, Supplier, Product, Category, Order, Warehouse, Payment, Shipment, …) | One table each | ✅ |
| Weak entities (Department, Dependent, Address, Order Line, PO Line) | Owner key + partial key as composite PK | ✅ |
| Multivalued attributes (Phones ×4) | `BranchPhone`, `EmployeePhone`, `CustomerPhone`, `SupplierPhone` | ✅ |
| Composite attribute (Employee Name = first + last) | `FirstName`, `LastName` | ✅ |
| Derived attributes (`Age`, `SellableQty`) | Not stored as separate columns; `Age` is derived from BirthDate and SellableQty is calculated as Quantity − ReservedQty in queries | ✅ |
| Disjoint-total specialization (Employment type, Customer type, Payment type) | Class-table inheritance, PK = FK to parent | ✅ (completeness needs enforcement, see §3) |
| Overlapping specialization (SalesRep / TechSupport) | Two independent subtype tables | ✅ |
| M:N relationships (Inventory, ProductComponent, ShipmentLine, CampaignOffer, Review) | Bridge tables with composite keys | ✅ |
| Ternary relationship (Campaign–Product–Branch) | `CampaignOffer` with 3-column PK | ✅ |
| Recursive relationships (Supervises, Category hierarchy, Product composition) | Self-referencing FKs | ✅ |

## 2. Design refinements applied (draft v2 → final)

| # | Topic | ERD (draft) | DBML (v2) | Refinement applied |
|---|---|---|---|---|
| 1 | **Branch alternate key** | `BranchCode (unique)` attribute | Column missing | Added `Branch.BranchCode varchar(20) NOT NULL UNIQUE` |
| 2 | **Customer email key** | `Email` drawn as a key attribute | Plain `NOT NULL`, duplicates allowed | Added `UNIQUE` on `Customer.Email` |
| 3 | **Salary placement** | `Salary` attached to generic EMPLOYEE | Only in `FullTimeEmployee` (documented as adopted decision) | ERD updated: `Salary` moved to FULL_TIME. PartTime uses `HourlyRate`, Contract uses `ContractValue` |
| 4 | **Cash receipt** | `Receipt` belongs to CASH payment | Column sat in `ShipmentLine` | Moved to `PaymentCash.Receipt` |
| 5 | **Review uniqueness** | "One review per Customer/Product" (rules page) | Stated in comments only, not in the table | Added `UNIQUE (CustomerID, ProductID)` to `ProductReview` |
| 6 | **Shipment address** | Structured immutable snapshot (rules page) | Had both a free-text `ShipToAddress` and the structured fields | Removed the redundant `ShipToAddress` |

Two smaller refinements were made at the same time:

* **Order `Subtotal` / `Total`** were drawn as *derived* (dashed) in the ERD, but the adopted decision is to store them as transaction snapshots. They are now solid attributes in the ERD.
* **`ShipmentLine` integrity:** the key `(ShipmentID, OrderID, LineNumber)` allowed a shipment line to point at an order line from a *different* order than its shipment. Added `UNIQUE (ShipmentID, OrderID)` on `Shipment` and a composite FK from `ShipmentLine` so both must agree.

## 3. Rules that foreign keys alone cannot enforce (to be implemented in SQL)

* Exactly one employment subtype per Employee; exactly one subtype per Customer; exactly one subtype per Payment, with `PaymentType` matching it.
* `ReservedQty ≤ Quantity` in Inventory; cumulative `ShippedQty` per order line ≤ ordered quantity.
* A department manager actually works in that department; no self-supervision; no `ProductComponent` self-reference or cycles.
* Stored order totals equal the sum of the lines (after discount/tax/rounding policy).

Approach in this fundamentals edition: enforce row-level rules with keys and CHECK constraints where possible; demonstrate cross-row rules with sample data and verification queries. These checks do not automatically prevent later manual edits from breaking those rules.

## 4. Decisions taken (previously open)

| Decision | Resolution | Implementation |
|---|---|---|
| `Supplier.TaxNumber` unique? | Yes, when present | Plain `UNIQUE (TaxNumber)`; SQL Server allows only one NULL in such a column |
| One agreement per supplier/product/date? | Yes | `UNIQUE (SupplierID, ProductID, AgreementDate)` (added to schema) |
| Department manager | Nullable at creation (circular FK with Employee); must be an employee of that department; mandatory afterwards | Nullable FK; manager membership and mandatory manager are checked by the sample data, not enforced; `CHECK` prevents self-supervision for `SupervisorEmpID` |
| Shipment destination | Immutable snapshot, no FK to `CustomerAddress` | Structured `ShipTo*` columns |
| Order money policy | `Discount` is a percent (0–100) per line. Line net = `Quantity × SalePrice × (1 − Discount/100)`, rounded half-up to 2 dp. `Subtotal` = sum of line nets. Prices are tax-inclusive, so `Total = Subtotal`; a tax or shipping column can be added later | Calculation policy documented and reflected in the sample data; no automatic recalculation object in this fundamentals edition |

## 5. Minor suggestions (optional)

* `Department` has only a number — consider adding a `Name`.
* `Employee.BranchID` is redundant with the department key but is required for the composite FK; keep it and document why.
* Add `ON DELETE` policies explicitly (most should be `NO ACTION`; owned child rows such as phones can `CASCADE`).

## 6. Implementation-level additions (schema v4)

Writing the SQL showed that a few rules are better enforced by the database itself than left to the sample data alone. These additions sit **below** the conceptual ERD (they do not change what the ERD says) and are recorded in `schema.dbml` v4:

| Addition | Why |
|---|---|
| `Employee.EmploymentType`, `Customer.CustomerType` and `PaymentType` copied into each subtype table, with a composite FK `(ID, Type)` to the parent and a `CHECK` on the constant value | Makes **disjointness** and **type matching** declarative: a row cannot be both full-time and part-time, and a card payment row cannot hang off a cash payment. *Totality* (every parent has a subtype row) is not enforced by keys; it is checked with queries V4/V6 in `sql/04_queries/001_verify_load.sql` |
| `StockReservation(OrderID, LineNumber, WarehouseID, ProductID, Quantity)` | Makes reservations traceable per order line and warehouse, so cancelling an order or shipping part of it can release exactly the right stock. `Inventory.ReservedQty` equals the sum of a product's reservations (the seed data respects this; this fundamentals edition keeps the sample data consistent and checks it with verification queries) |
| `UNIQUE (OrderID, LineNumber, ProductID)` on `OrderLine` | Lets a reservation prove it reserves the product the line actually ordered |
| `Department.Name` | Departments with only a number are unreadable in reports |
| `Inventory.SellableQty` as a derived value (not stored in this fundamentals edition) | Implements the derived attribute shown in the ERD; the core queries simply use `Quantity - ReservedQty` |

The conceptual `Retail_ERD.drawio` was intentionally **not** changed for these additions; the data dictionary and the per-domain diagrams reflect the implemented schema (45 tables).
