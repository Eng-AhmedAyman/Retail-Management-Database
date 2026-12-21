# Normalization Review

This note checks the relational schema (`diagrams/schema.dbml`, 45 tables) against **1NF, 2NF and 3NF**, explains how the design reaches them, and lists the places where it **deliberately** does not. Every deviation is a conscious trade-off, not an oversight.

## Summary

| Normal form | Result |
|---|---|
| **1NF** | All 45 tables satisfy it |
| **2NF** | All tables satisfy it except two deliberate partial dependencies (`ShipmentLine.OrderID`, `StockReservation.ProductID`) |
| **3NF** | All tables satisfy it except one transitive dependency (`LoyaltyAccount.Level` ← `Points`) and a few stored or snapshot values listed in the last section |

## 1NF — atomic values, no repeating groups

Rule: every column holds one atomic value, and there are no repeating groups such as `Phone1, Phone2, Phone3`.

| Situation in the ERD | How the schema handles it |
|---|---|
| Multivalued attribute **Phone** (branch, employee, customer, supplier) | One child table per owner: `BranchPhone`, `EmployeePhone`, `CustomerPhone`, `SupplierPhone`, keyed by (owner, `PhoneNumber`) |
| Composite attribute **Name** of an employee | Split into `FirstName` and `LastName` |
| Composite attribute **Address** of a customer | `CustomerAddress(CustomerID, AddressNo, Street, City)`, so a customer can have several addresses |
| Shipment destination | Split into `ShipToStreet`, `ShipToCity`, `ShipToPostalCode`, `ShipToCountry` |
| Employee dependents | Separate table `Dependent` (one row per dependent) instead of a list in `Employee` |
| Bundle contents | `ProductComponent` bridge table instead of a list of component IDs in `Product` |
| Derived attribute **Age** | Not stored; computed from `BirthDate` when needed |

Free-text columns that the application treats as one value (`Branch.Address`, `Employee.Address`, `Supplier.Address`) are kept atomic on purpose; they are never searched or grouped by part.

## 2NF — no partial dependency on a composite key

Rule: in a table with a composite primary key, every non-key column must depend on the **whole** key.

| Table | Key | Why it is in 2NF |
|---|---|---|
| `Department` | (BranchID, DeptNumber) | `Name` and `ManagerEmpID` describe one department of one branch |
| `Dependent` | (EmpID, DependentName) | `BirthDate`, `Gender`, `Relationship` describe that dependent of that employee |
| `CustomerAddress` | (CustomerID, AddressNo) | `Street`, `City` belong to that numbered address |
| `OrderLine` | (OrderID, LineNumber) | `ProductID`, `Quantity`, `SalePrice`, `Discount` describe that line, not the whole order |
| `PurchaseOrderLine` | (PO_ID, LineNumber) | Same reasoning |
| `Inventory` | (WarehouseID, ProductID) | `Quantity`, `ReservedQty`, `ReorderLevel` exist only for that product in that warehouse |
| `ProductComponent` | (ProductID, ComponentProductID) | `ComponentQty` is the quantity of that component in that bundle |
| `CampaignOffer` | (CampaignID, ProductID, BranchID) | `DiscountRate` depends on all three |
| Phone tables | (owner, PhoneNumber) | No other columns |

Tables with a single-column key (all others) cannot have a partial dependency.

### Deliberate 2NF deviations

| Where | Dependency | Why it is kept |
|---|---|---|
| `ShipmentLine` (key: ShipmentID, OrderID, LineNumber) | `OrderID` is determined by `ShipmentID` alone (each shipment belongs to one order) | Keeping `OrderID` in the key lets two composite foreign keys guarantee that a shipment line points at an order line **of the same order as its shipment** |
| `StockReservation` (key: OrderID, LineNumber, WarehouseID) | `ProductID` is determined by (OrderID, LineNumber) | Needed for the composite foreign keys to `OrderLine` and `Inventory`, so a reservation always names the product the line ordered and a product that exists in that warehouse |

Both are "redundant key columns used to make a foreign key stronger". Without them a wrong combination would be possible.

## 3NF — no transitive dependency between non-key columns

Rule: a non-key column must depend on the key, not on another non-key column.

How the design avoids them:

* Descriptive data lives where it belongs and is referenced by key: `Employee` stores `(BranchID, DeptNumber)`, not the department name; `Product` stores `CategoryID`, not the category name; `Warehouse` stores `BranchID`, not the branch address; `OrderHeader` stores `CustomerID`, `SalesRepID`, `BranchID`, not their names.
* Subtype attributes are separated into class-table subtypes (`FullTimeEmployee` / `PartTimeEmployee` / `ContractEmployee`, `IndividualCustomer` / `CorporateCustomer`, the four payment tables), so there are no columns that are NULL for half the rows and no hidden dependencies on a "type" column.
* Lookup values with attributes of their own (`Category`, `DeliveryCompany`, `Supplier`, `Course`) have their own tables.

### Deviations and stored values

| Item | What the "pure" design would do | Why this edition keeps it | Risk and control |
|---|---|---|---|
| `LoyaltyAccount.Level` depends on `Points` | Compute the tier from points in a query | The tier can be granted manually (e.g. a promotion), so it is treated as a status of the account | The sample data sets it from points; nothing enforces the link, so a manual change could make them disagree |
| `OrderHeader.Subtotal` / `Total` | Always compute from `OrderLine` | A confirmed order keeps the money that was agreed, even if prices change later; also faster to report | Must equal the sum of lines; checked by `001_verify_load.sql` (V3) |
| `Inventory.ReservedQty` | Sum `StockReservation` on demand | Quick availability checks | Must equal the sum of reservations; checked by V5 |
| `OrderLine.SalePrice` vs `Product.Price` | — | A **snapshot** of the price at order time. It is history, not duplicate data | None |
| `Shipment.ShipTo*` vs `CustomerAddress` | Foreign key to the customer's address | The address printed on the parcel must not change if the customer edits their address later | None |
| `Shipment.ShipToCity` and `ShipToPostalCode` | A postal-code table | Free-form delivery label for a small project | Not validated against a postal list |
| `EmploymentType`, `CustomerType`, `PaymentType` repeated in subtype tables | Only in the parent | The copy plus a composite foreign key makes the database reject a row that belongs to two subtypes or to the wrong one | Value is a constant per table (CHECK) |
| `CorporateCustomer.CompanyName` next to `Customer.Name` | Single name column | `Name` is the display name and `CompanyName` the legal name; they can differ | Could be merged in a simpler design |

## How to explain this in one minute

> The tables are in third normal form: phones and dependents became child tables, composite attributes were split, and descriptive data is referenced by key. I kept a few stored values on purpose: order totals and reserved stock for speed, price and address snapshots for history, and a couple of extra key columns so foreign keys can enforce that subtype rows and shipment lines match their parents. Each of these is documented, and the verification queries prove the sample data is consistent.
