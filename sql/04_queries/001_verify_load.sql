/* ============================================================
   Step 1 after loading the data: did everything arrive and is it consistent?
   Every "expect 0 rows" query below should return an empty result.
   ============================================================ */
USE RetailDB;
GO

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

-- V2. Orders without any line (expect 0 rows)
SELECT h.OrderID
FROM dbo.OrderHeader h
LEFT JOIN dbo.OrderLine l ON l.OrderID = h.OrderID
WHERE l.OrderID IS NULL;

-- V3. Stored order total differs from the sum of its lines (expect 0 rows)
SELECT h.OrderID, h.Total, SUM(ROUND(l.Quantity * l.SalePrice * (100 - l.Discount) / 100.0, 2)) AS LinesTotal
FROM dbo.OrderHeader h
JOIN dbo.OrderLine l ON l.OrderID = h.OrderID
GROUP BY h.OrderID, h.Total
HAVING ABS(h.Total - SUM(ROUND(l.Quantity * l.SalePrice * (100 - l.Discount) / 100.0, 2))) > 0.005;

-- V4. Employees that have no employment subtype row (expect 0 rows)
SELECT e.EmpID, e.FirstName, e.LastName
FROM dbo.Employee e
LEFT JOIN dbo.FullTimeEmployee f ON f.EmpID = e.EmpID
LEFT JOIN dbo.PartTimeEmployee p ON p.EmpID = e.EmpID
LEFT JOIN dbo.ContractEmployee c ON c.EmpID = e.EmpID
WHERE f.EmpID IS NULL AND p.EmpID IS NULL AND c.EmpID IS NULL;

-- V5. Inventory.ReservedQty differs from the sum of reservations (expect 0 rows)
SELECT i.WarehouseID, i.ProductID, i.ReservedQty, SUM(r.Quantity) AS ReservedInReservations
FROM dbo.Inventory i
JOIN dbo.StockReservation r ON r.WarehouseID = i.WarehouseID AND r.ProductID = i.ProductID
GROUP BY i.WarehouseID, i.ProductID, i.ReservedQty
HAVING i.ReservedQty <> SUM(r.Quantity);

-- V6. Customers without a subtype row (expect 0 rows)
SELECT c.CustomerID, c.Name
FROM dbo.Customer c
LEFT JOIN dbo.IndividualCustomer i ON i.CustomerID = c.CustomerID
LEFT JOIN dbo.CorporateCustomer  k ON k.CustomerID = c.CustomerID
WHERE i.CustomerID IS NULL AND k.CustomerID IS NULL;
GO
