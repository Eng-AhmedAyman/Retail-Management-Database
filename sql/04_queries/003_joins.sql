/* ============================================================
   Joins: INNER, LEFT, self-joins, composite keys, specialization tables.
   ============================================================ */
USE RetailDB;
GO

-- 1. Products with their category (INNER JOIN)
SELECT p.ProductID, p.Name AS Product, c.Name AS Category, p.Price
FROM dbo.Product p
JOIN dbo.Category c ON c.CategoryID = p.CategoryID
ORDER BY c.Name, p.Name;

-- 2. Employees with branch and department (join on a composite key)
SELECT e.EmpID, e.FirstName + N' ' + e.LastName AS Employee, b.Name AS Branch, d.Name AS Department
FROM dbo.Employee e
JOIN dbo.Branch b     ON b.BranchID = e.BranchID
JOIN dbo.Department d ON d.BranchID = e.BranchID AND d.DeptNumber = e.DeptNumber
ORDER BY b.Name, d.Name, e.LastName;

-- 3. Orders with customer, branch and sales rep
SELECT h.OrderID, h.OrderDate, c.Name AS Customer, b.Name AS Branch,
       r.FirstName + N' ' + r.LastName AS SalesRep, h.Total
FROM dbo.OrderHeader h
JOIN dbo.Customer c ON c.CustomerID = h.CustomerID
JOIN dbo.Branch b   ON b.BranchID = h.BranchID
JOIN dbo.Employee r ON r.EmpID = h.SalesRepID
ORDER BY h.OrderDate DESC, h.OrderID DESC;

-- 4. What is inside order 1? (order line -> product)
SELECT l.LineNumber, p.Name AS Product, l.Quantity, l.SalePrice, l.Discount
FROM dbo.OrderLine l
JOIN dbo.Product p ON p.ProductID = l.ProductID
WHERE l.OrderID = 1
ORDER BY l.LineNumber;

-- 5. Customers who never placed an order (LEFT JOIN ... IS NULL)
SELECT c.CustomerID, c.Name
FROM dbo.Customer c
LEFT JOIN dbo.OrderHeader h ON h.CustomerID = c.CustomerID
WHERE h.OrderID IS NULL;

-- 6. Products that were never sold
SELECT p.ProductID, p.Name, p.Status
FROM dbo.Product p
LEFT JOIN dbo.OrderLine l ON l.ProductID = p.ProductID
WHERE l.OrderID IS NULL;

-- 7. Each employee with their supervisor (self-join)
SELECT e.FirstName + N' ' + e.LastName AS Employee,
       s.FirstName + N' ' + s.LastName AS Supervisor
FROM dbo.Employee e
LEFT JOIN dbo.Employee s ON s.EmpID = e.SupervisorEmpID
ORDER BY Supervisor, Employee;

-- 8. Category with its parent category (self-join, roots have no parent)
SELECT c.Name AS Category, p.Name AS ParentCategory
FROM dbo.Category c
LEFT JOIN dbo.Category p ON p.CategoryID = c.ParentCategoryID
ORDER BY ParentCategory, Category;

-- 9. Customers and their loyalty account (customers without one show NULL)
SELECT c.Name, la.MembershipNo, la.Level, la.Points
FROM dbo.Customer c
LEFT JOIN dbo.LoyaltyAccount la ON la.CustomerID = c.CustomerID
ORDER BY la.Points DESC;

-- 10. Payments with the details of their specialization (cash / card / bank / wallet)
SELECT p.PaymentID, p.OrderID, p.PaymentType, p.Amount,
       cash.Receipt, card.LastFour, bank.Bank, w.Provider
FROM dbo.Payment p
LEFT JOIN dbo.PaymentCash         cash ON cash.PaymentID = p.PaymentID
LEFT JOIN dbo.PaymentCard         card ON card.PaymentID = p.PaymentID
LEFT JOIN dbo.PaymentBankTransfer bank ON bank.PaymentID = p.PaymentID
LEFT JOIN dbo.PaymentWallet       w    ON w.PaymentID    = p.PaymentID
ORDER BY p.PaymentID;

-- 11. Shipments with delivery company, order and customer
SELECT s.ShipmentID, s.TrackingNumber, dc.Name AS DeliveryCompany, h.OrderID, c.Name AS Customer, s.ShipToCity, s.Status
FROM dbo.Shipment s
JOIN dbo.DeliveryCompany dc ON dc.CompanyID = s.CompanyID
JOIN dbo.OrderHeader h      ON h.OrderID = s.OrderID
JOIN dbo.Customer c         ON c.CustomerID = h.CustomerID
ORDER BY s.ShipDate DESC;

-- 12. Stock per warehouse and product
SELECT w.Name AS Warehouse, b.Name AS Branch, p.Name AS Product, i.Quantity, i.ReservedQty
FROM dbo.Inventory i
JOIN dbo.Warehouse w ON w.WarehouseID = i.WarehouseID
JOIN dbo.Branch b    ON b.BranchID = w.BranchID
JOIN dbo.Product p   ON p.ProductID = i.ProductID
ORDER BY w.Name, p.Name;

-- 13. Bundle contents (a product that contains other products)
SELECT bun.Name AS Bundle, comp.Name AS Component, pc.ComponentQty
FROM dbo.ProductComponent pc
JOIN dbo.Product bun  ON bun.ProductID  = pc.ProductID
JOIN dbo.Product comp ON comp.ProductID = pc.ComponentProductID
ORDER BY bun.Name, comp.Name;

-- 14. CROSS JOIN: every branch paired with every delivery company
SELECT b.Name AS Branch, dc.Name AS DeliveryCompany
FROM dbo.Branch b
CROSS JOIN dbo.DeliveryCompany dc
ORDER BY b.Name, dc.Name;

-- 15. Supplier agreements and their audits (not every agreement was audited)
SELECT s.CompanyName AS Supplier, p.Name AS Product, a.AgreementPrice, a.AgreementDate, au.AuditDate, au.Score, au.ApprovalStatus
FROM dbo.SupplyAgreement a
JOIN dbo.Supplier s ON s.SupplierID = a.SupplierID
JOIN dbo.Product p  ON p.ProductID = a.ProductID
LEFT JOIN dbo.Audit au ON au.AgreementID = a.AgreementID
ORDER BY s.CompanyName, p.Name;
GO
