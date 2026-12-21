# Design Decisions

| Area | Decision |
|---|---|
| Employment type | Disjoint + total: exactly one of FullTime / PartTime / Contract |
| Employee roles | SalesRep and TechSupport overlap, independent of employment type |
| Customer type | Disjoint + total: Individual or Corporate |
| Loyalty | At most one `LoyaltyAccount` per customer |
| Reviews | One `ProductReview` per customer/product pair (surrogate `ReviewID` + unique pair) |
| Shipping | Shipments may split order lines; ship-to address is stored as an immutable snapshot |
| Order totals | `Subtotal` / `Total` are stored snapshots; recalculation policy defined in SQL |
| Weak entities | Owner key + partial key: Department, Dependent, CustomerAddress, OrderLine, PurchaseOrderLine |
| M:N relationships | Bridge tables with composite keys: ProductComponent, Inventory, CampaignOffer, ShipmentLine |
| Subtype mapping | Class-table inheritance (subtype PK = FK to parent) |
| Target platform | Microsoft SQL Server |
| Supplier tax number | Plain `UNIQUE` (SQL Server allows only one NULL, so at most one supplier may omit it) |
| Supply agreements | Unique per supplier, product and agreement date |
| Department manager | Nullable at creation, must belong to the department, mandatory is a documented rule, not enforced by the database |
| Order money | Percent discount per line, half-up rounding to 2 dp, tax-inclusive prices, `Total = Subtotal` |
| Stock | Reserved when an order is placed (`StockReservation`), consumed from the reserving warehouse when it ships, released on cancellation; the sample records illustrate the intended workflow |
| Order lifecycle | Pending → Confirmed (partial payment) → Paid → Shipped → Delivered; Cancelled from Pending / Confirmed / Paid |
| Scope | Fundamentals-only portfolio: DDL, keys, constraints, sample data, DML, joins, aggregation, subqueries, and verification queries; no advanced SQL objects |
| Cross-row rules | Sample data and verification queries demonstrate selected multi-row business rules; they are not automatically enforced after arbitrary manual edits |
| Reviews | Only customers with a delivered order for the product may review it |
| Orders | Never deleted; final statuses (Cancelled, Delivered) cannot change |

