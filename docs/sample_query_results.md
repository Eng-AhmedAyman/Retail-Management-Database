# Sample query results

These tables show what the queries in [`sql/04_queries`](../sql/04_queries) return on the provided sample data. They were **computed from the generated data set** (the same rows as `sql/03_seed_data`), not copied from SSMS, so formatting can differ slightly in SQL Server: `AVG` shows more decimals, `datetime2` shows fractional seconds, and long money values have no thousands separators. Run the files yourself to see the live output.


## Row counts after loading

`001_verify_load.sql` — V1

```sql
-- V1. Row counts of the main tables
SELECT 'Branch' AS TableName, COUNT(*) AS Rows_ FROM dbo.Branch
UNION ALL SELECT 'Employee',      COUNT(*) FROM dbo.Employee
UNION ALL SELECT 'Customer',      COUNT(*) FROM dbo.Customer
UNION ALL SELECT 'Supplier',      COUNT(*) FROM dbo.Supplier
UNION ALL SELECT 'Product',       COUNT(*) FROM dbo.Product
UNION ALL SELECT 'Warehouse',     COUNT(*) FROM dbo.Warehouse
UNION ALL SELECT 'Inventory',     COUNT(*) FROM dbo.Inventory
UNION ALL SELECT 'OrderHeader',   COUNT(*) FROM dbo.OrderHeader
UNION ALL SELECT 'OrderLine',     COUNT(*) FROM dbo.OrderLine
UNION ALL SELECT 'Payment',       COUNT(*) FROM dbo.Payment
UNION ALL SELECT 'Shipment',      COUNT(*) FROM dbo.Shipment
UNION ALL SELECT 'ShipmentLine',  COUNT(*) FROM dbo.ShipmentLine
UNION ALL SELECT 'PurchaseOrder', COUNT(*) FROM dbo.PurchaseOrder
UNION ALL SELECT 'ProductReview', COUNT(*) FROM dbo.ProductReview;
```

| TableName | Rows_ |
|---|---|
| Branch | 3 |
| Employee | 30 |
| Customer | 30 |
| Supplier | 6 |
| Product | 37 |
| Warehouse | 5 |
| Inventory | 152 |
| OrderHeader | 160 |
| OrderLine | 344 |
| Payment | 171 |
| Shipment | 152 |
| ShipmentLine | 285 |
| PurchaseOrder | 16 |
| ProductReview | 48 |

## Employees per branch

`004_aggregation.sql` — 004 · query 1

```sql
-- 1. Employees per branch
SELECT b.Name AS Branch, COUNT(*) AS Employees
FROM dbo.Employee e
JOIN dbo.Branch b ON b.BranchID = e.BranchID
GROUP BY b.Name
ORDER BY Employees DESC, Branch;
```

| Branch | Employees |
|---|---|
| Alexandria Smouha Branch | 10 |
| Cairo Downtown Branch | 10 |
| Giza Mohandessin Branch | 10 |

## Revenue per branch

`004_aggregation.sql` — 004 · query 4

```sql
-- 4. Revenue and number of orders per branch
SELECT b.Name AS Branch, COUNT(*) AS Orders, SUM(h.Total) AS Revenue, AVG(h.Total) AS AvgOrderValue
FROM dbo.OrderHeader h
JOIN dbo.Branch b ON b.BranchID = h.BranchID
WHERE h.Status <> N'Cancelled'
GROUP BY b.Name
ORDER BY Revenue DESC;
```

| Branch | Orders | Revenue | AvgOrderValue |
|---|---|---|---|
| Cairo Downtown Branch | 72 | 2,344,855.09 | 32,567.43 |
| Alexandria Smouha Branch | 42 | 1,250,127.15 | 29,764.93 |
| Giza Mohandessin Branch | 31 | 694,957.15 | 22,417.97 |

## Orders per status

`004_aggregation.sql` — 004 · query 5

```sql
-- 5. Orders and value per status
SELECT Status, COUNT(*) AS Orders, SUM(Total) AS Value
FROM dbo.OrderHeader
GROUP BY Status
ORDER BY Orders DESC, Status;
```

| Status | Orders | Value |
|---|---|---|
| Delivered | 106 | 3,114,836.03 |
| Paid | 16 | 426,380.26 |
| Cancelled | 15 | 685,181.18 |
| Shipped | 12 | 466,204.10 |
| Confirmed | 6 | 207,278.00 |
| Pending | 5 | 75,241.00 |

## Ten best-selling products

`004_aggregation.sql` — 004 · query 7

```sql
-- 7. Ten best-selling products by units
SELECT TOP (10) p.Name AS Product, SUM(l.Quantity) AS UnitsSold
FROM dbo.OrderLine l
JOIN dbo.Product p     ON p.ProductID = l.ProductID
JOIN dbo.OrderHeader h ON h.OrderID = l.OrderID
WHERE h.Status <> N'Cancelled'
GROUP BY p.Name
ORDER BY UnitsSold DESC, Product;
```

| Product | UnitsSold |
|---|---|
| HomePro Steam Iron | 31 |
| Boomy Portable Speaker | 25 |
| HomePro Blender 1.5L | 25 |
| Wireless Mouse M20 | 25 |
| Webcam HD 1080p | 24 |
| Zenix Wireless Headphones H1 | 21 |
| HomePro Electric Kettle | 20 |
| Zenix Soundbar S2 | 19 |
| ErgoDesk Standing Desk | 18 |
| HomePro Robot Vacuum R1 | 18 |

## Money received per payment method

`004_aggregation.sql` — 004 · query 11

```sql
-- 11. Money received per payment method (completed payments only)
SELECT PaymentType, COUNT(*) AS Payments, SUM(Amount) AS Total
FROM dbo.Payment
WHERE Status = N'Completed'
GROUP BY PaymentType
ORDER BY Total DESC;
```

| PaymentType | Payments | Total |
|---|---|---|
| CARD | 78 | 1,959,496.20 |
| CASH | 36 | 836,445.38 |
| WALLET | 27 | 647,148.69 |
| BANK | 23 | 606,086.22 |

## Price range per category

`004_aggregation.sql` — 004 · query 14

```sql
-- 14. Cheapest, dearest and average price per category
SELECT c.Name AS Category, MIN(p.Price) AS Cheapest, MAX(p.Price) AS Dearest, AVG(p.Price) AS AvgPrice
FROM dbo.Product p
JOIN dbo.Category c ON c.CategoryID = p.CategoryID
GROUP BY c.Name
ORDER BY AvgPrice DESC, Category;
```

| Category | Cheapest | Dearest | AvgPrice |
|---|---|---|---|
| Laptops & Computers | 7,499.00 | 45,999.00 | 25,899.00 |
| Bundles | 5,999.00 | 52,999.00 | 25,832.33 |
| Mobile Phones | 6,999.00 | 21,999.00 | 13,124.00 |
| TV & Audio | 1,299.00 | 18,999.00 | 7,119.00 |
| Living Room | 2,499.00 | 14,999.00 | 6,932.33 |
| Cleaning Appliances | 899.00 | 8,999.00 | 4,465.67 |
| Office Furniture | 1,999.00 | 6,999.00 | 4,332.33 |
| Kitchen Appliances | 649.00 | 3,299.00 | 1,929.00 |
| Computer Accessories | 349.00 | 4,999.00 | 1,890.67 |

## Orders with customer, branch and sales rep

`003_joins.sql` — 003 · query 3 (first 5 of 160 rows)

```sql
-- 3. Orders with customer, branch and sales rep
SELECT h.OrderID, h.OrderDate, c.Name AS Customer, b.Name AS Branch,
       r.FirstName + N' ' + r.LastName AS SalesRep, h.Total
FROM dbo.OrderHeader h
JOIN dbo.Customer c ON c.CustomerID = h.CustomerID
JOIN dbo.Branch b   ON b.BranchID = h.BranchID
JOIN dbo.Employee r ON r.EmpID = h.SalesRepID
ORDER BY h.OrderDate DESC, h.OrderID DESC;
```

| OrderID | OrderDate | Customer | Branch | SalesRep | Total |
|---|---|---|---|---|---|
| 160 | 2026-12-18 13:12 | Tarek Metwally | Giza Mohandessin Branch | Aya Ashour | 3,596.00 |
| 159 | 2026-12-18 10:56 | Nesma Badawi | Giza Mohandessin Branch | Eman Ashour | 4,999.00 |
| 158 | 2026-12-17 10:26 | Mina Soliman | Cairo Downtown Branch | Salma Ragab | 60,192.00 |
| 156 | 2026-12-16 19:45 | Mina Abdelrahman | Cairo Downtown Branch | Eman Gamal | 2,697.00 |
| 157 | 2026-12-16 13:38 | Nile Valley Schools | Alexandria Smouha Branch | Nadine Metwally | 40,547.20 |

## Bundle contents

`003_joins.sql` — 003 · query 13

```sql
-- 13. Bundle contents (a product that contains other products)
SELECT bun.Name AS Bundle, comp.Name AS Component, pc.ComponentQty
FROM dbo.ProductComponent pc
JOIN dbo.Product bun  ON bun.ProductID  = pc.ProductID
JOIN dbo.Product comp ON comp.ProductID = pc.ComponentProductID
ORDER BY bun.Name, comp.Name;
```

| Bundle | Component | ComponentQty |
|---|---|---|
| Gamer Setup Bundle | 27" Monitor QHD | 1 |
| Gamer Setup Bundle | Mechanical Keyboard K8 | 1 |
| Gamer Setup Bundle | Wireless Mouse M20 | 1 |
| Gamer Setup Bundle | Zenix Gamer X | 1 |
| Gamer Setup Bundle | Zenix Wireless Headphones H1 | 1 |
| Home Office Starter Bundle | ErgoChair Office Chair | 1 |
| Home Office Starter Bundle | Novatek Student 14 | 1 |
| Home Office Starter Bundle | Wireless Mouse M20 | 1 |
| Smart Kitchen Bundle | HomePro Air Fryer 5L | 1 |
| Smart Kitchen Bundle | HomePro Blender 1.5L | 1 |
| Smart Kitchen Bundle | HomePro Coffee Maker | 1 |
| Smart Kitchen Bundle | HomePro Electric Kettle | 1 |

## The best-paid full-time employee

`005_subqueries_and_sets.sql` — 005 · query 6

```sql
-- 6. The best-paid full-time employee
SELECT e.FirstName + N' ' + e.LastName AS Employee, f.Salary
FROM dbo.FullTimeEmployee f
JOIN dbo.Employee e ON e.EmpID = f.EmpID
WHERE f.Salary = (SELECT MAX(Salary) FROM dbo.FullTimeEmployee);
```

| Employee | Salary |
|---|---|
| Nadine Metwally | 41,500.00 |

## The customer who spent the most

`005_subqueries_and_sets.sql` — 005 · query 9

```sql
-- 9. The customer who spent the most (derived table)
SELECT TOP (1) c.Name, t.Spent
FROM (SELECT CustomerID, SUM(Total) AS Spent
      FROM dbo.OrderHeader
      WHERE Status <> N'Cancelled'
      GROUP BY CustomerID) t
JOIN dbo.Customer c ON c.CustomerID = t.CustomerID
ORDER BY t.Spent DESC;
```

| Name | Spent |
|---|---|
| Mohamed Younes | 551,464.00 |
