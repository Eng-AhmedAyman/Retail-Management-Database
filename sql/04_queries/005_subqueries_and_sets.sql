/* ============================================================
   Subqueries (scalar, IN, EXISTS, correlated, derived table) and set operators.
   ============================================================ */
USE RetailDB;
GO

-- 1. Products priced above the average price (scalar subquery)
SELECT Name, Price
FROM dbo.Product
WHERE Price > (SELECT AVG(Price) FROM dbo.Product)
ORDER BY Price DESC;

-- 2. Customers who placed at least one order (IN)
SELECT CustomerID, Name
FROM dbo.Customer
WHERE CustomerID IN (SELECT CustomerID FROM dbo.OrderHeader);

-- 3. Customers who never ordered (NOT EXISTS)
SELECT c.CustomerID, c.Name
FROM dbo.Customer c
WHERE NOT EXISTS (SELECT 1 FROM dbo.OrderHeader h WHERE h.CustomerID = c.CustomerID);

-- 4. Orders bigger than the average order
SELECT OrderID, OrderDate, Total
FROM dbo.OrderHeader
WHERE Total > (SELECT AVG(Total) FROM dbo.OrderHeader)
ORDER BY Total DESC;

-- 5. Each product against the average price of its own category (correlated subquery)
SELECT p.Name, p.Price,
       (SELECT AVG(p2.Price) FROM dbo.Product p2 WHERE p2.CategoryID = p.CategoryID) AS CategoryAvgPrice
FROM dbo.Product p
ORDER BY p.CategoryID, p.Price DESC;

-- 6. The best-paid full-time employee
SELECT e.FirstName + N' ' + e.LastName AS Employee, f.Salary
FROM dbo.FullTimeEmployee f
JOIN dbo.Employee e ON e.EmpID = f.EmpID
WHERE f.Salary = (SELECT MAX(Salary) FROM dbo.FullTimeEmployee);

-- 7. Employees who earn more than the average of their own department
SELECT e.FirstName + N' ' + e.LastName AS Employee, f.Salary
FROM dbo.FullTimeEmployee f
JOIN dbo.Employee e ON e.EmpID = f.EmpID
WHERE f.Salary > (SELECT AVG(f2.Salary)
                  FROM dbo.FullTimeEmployee f2
                  JOIN dbo.Employee e2 ON e2.EmpID = f2.EmpID
                  WHERE e2.BranchID = e.BranchID AND e2.DeptNumber = e.DeptNumber)
ORDER BY f.Salary DESC;

-- 8. Orders that have at least one shipment (EXISTS)
SELECT h.OrderID, h.Status
FROM dbo.OrderHeader h
WHERE EXISTS (SELECT 1 FROM dbo.Shipment s WHERE s.OrderID = h.OrderID);

-- 9. The customer who spent the most (derived table)
SELECT TOP (1) c.Name, t.Spent
FROM (SELECT CustomerID, SUM(Total) AS Spent
      FROM dbo.OrderHeader
      WHERE Status <> N'Cancelled'
      GROUP BY CustomerID) t
JOIN dbo.Customer c ON c.CustomerID = t.CustomerID
ORDER BY t.Spent DESC;

-- 10. UNION: one contact list made of employees and corporate contacts
SELECT FirstName + N' ' + LastName AS ContactName, N'Employee' AS Source FROM dbo.Employee
UNION
SELECT Contact, N'Corporate customer' FROM dbo.CorporateCustomer
ORDER BY ContactName;

-- 11. INTERSECT: customers who bought both a phone and a laptop
SELECT h.CustomerID
FROM dbo.OrderHeader h JOIN dbo.OrderLine l ON l.OrderID = h.OrderID JOIN dbo.Product p ON p.ProductID = l.ProductID
WHERE p.CategoryID = 2 AND h.Status <> N'Cancelled'
INTERSECT
SELECT h.CustomerID
FROM dbo.OrderHeader h JOIN dbo.OrderLine l ON l.OrderID = h.OrderID JOIN dbo.Product p ON p.ProductID = l.ProductID
WHERE p.CategoryID = 3 AND h.Status <> N'Cancelled';

-- 12. EXCEPT: products stocked in the Cairo main warehouse (1) but not in the downtown backroom (2)
SELECT ProductID FROM dbo.Inventory WHERE WarehouseID = 1
EXCEPT
SELECT ProductID FROM dbo.Inventory WHERE WarehouseID = 2;

-- 13. Employees who are both sales reps and tech support (overlapping specialization)
SELECT e.FirstName + N' ' + e.LastName AS Employee
FROM dbo.Employee e
WHERE e.EmpID IN (SELECT EmpID FROM dbo.SalesRep)
  AND e.EmpID IN (SELECT EmpID FROM dbo.TechSupport);

-- 14. Stock that is running low: sellable units (on hand minus reserved) at or below the reorder level
SELECT w.Name AS Warehouse, p.Name AS Product, i.Quantity, i.ReservedQty, i.Quantity - i.ReservedQty AS Sellable, i.ReorderLevel
FROM dbo.Inventory i
JOIN dbo.Warehouse w ON w.WarehouseID = i.WarehouseID
JOIN dbo.Product p   ON p.ProductID = i.ProductID
WHERE i.Quantity - i.ReservedQty <= i.ReorderLevel AND p.Status = N'Active'
ORDER BY Sellable;
GO
