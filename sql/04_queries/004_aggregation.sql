/* ============================================================
   Aggregation: COUNT / SUM / AVG / MIN / MAX, GROUP BY, HAVING.
   Cancelled orders are excluded from revenue figures.
   ============================================================ */
USE RetailDB;
GO

-- 1. Employees per branch
SELECT b.Name AS Branch, COUNT(*) AS Employees
FROM dbo.Employee e
JOIN dbo.Branch b ON b.BranchID = e.BranchID
GROUP BY b.Name
ORDER BY Employees DESC, Branch;

-- 2. Employees per employment type
SELECT EmploymentType, COUNT(*) AS Employees
FROM dbo.Employee
GROUP BY EmploymentType;

-- 3. Average full-time salary per department
SELECT d.Name AS Department, COUNT(*) AS Employees, AVG(f.Salary) AS AvgSalary, MIN(f.Salary) AS MinSalary, MAX(f.Salary) AS MaxSalary
FROM dbo.FullTimeEmployee f
JOIN dbo.Employee e   ON e.EmpID = f.EmpID
JOIN dbo.Department d ON d.BranchID = e.BranchID AND d.DeptNumber = e.DeptNumber
GROUP BY d.Name
ORDER BY AvgSalary DESC;

-- 4. Revenue and number of orders per branch
SELECT b.Name AS Branch, COUNT(*) AS Orders, SUM(h.Total) AS Revenue, AVG(h.Total) AS AvgOrderValue
FROM dbo.OrderHeader h
JOIN dbo.Branch b ON b.BranchID = h.BranchID
WHERE h.Status <> N'Cancelled'
GROUP BY b.Name
ORDER BY Revenue DESC;

-- 5. Orders and value per status
SELECT Status, COUNT(*) AS Orders, SUM(Total) AS Value
FROM dbo.OrderHeader
GROUP BY Status
ORDER BY Orders DESC, Status;

-- 6. Monthly revenue
SELECT YEAR(OrderDate) AS SalesYear, MONTH(OrderDate) AS SalesMonth, COUNT(*) AS Orders, SUM(Total) AS Revenue
FROM dbo.OrderHeader
WHERE Status <> N'Cancelled'
GROUP BY YEAR(OrderDate), MONTH(OrderDate)
ORDER BY SalesYear, SalesMonth;

-- 7. Ten best-selling products by units
SELECT TOP (10) p.Name AS Product, SUM(l.Quantity) AS UnitsSold
FROM dbo.OrderLine l
JOIN dbo.Product p     ON p.ProductID = l.ProductID
JOIN dbo.OrderHeader h ON h.OrderID = l.OrderID
WHERE h.Status <> N'Cancelled'
GROUP BY p.Name
ORDER BY UnitsSold DESC, Product;

-- 8. Categories that contain more than 3 products (HAVING)
SELECT c.Name AS Category, COUNT(*) AS Products
FROM dbo.Product p
JOIN dbo.Category c ON c.CategoryID = p.CategoryID
GROUP BY c.Name
HAVING COUNT(*) > 3;

-- 9. Customers with at least 5 orders (HAVING)
SELECT c.Name, COUNT(*) AS Orders, SUM(h.Total) AS Spent
FROM dbo.OrderHeader h
JOIN dbo.Customer c ON c.CustomerID = h.CustomerID
WHERE h.Status <> N'Cancelled'
GROUP BY c.Name
HAVING COUNT(*) >= 5
ORDER BY Spent DESC;

-- 10. Average rating of products with at least 3 reviews
SELECT p.Name AS Product, COUNT(*) AS Reviews, AVG(CAST(r.Rating AS decimal(4,2))) AS AvgRating
FROM dbo.ProductReview r
JOIN dbo.Product p ON p.ProductID = r.ProductID
GROUP BY p.Name
HAVING COUNT(*) >= 3
ORDER BY AvgRating DESC;

-- 11. Money received per payment method (completed payments only)
SELECT PaymentType, COUNT(*) AS Payments, SUM(Amount) AS Total
FROM dbo.Payment
WHERE Status = N'Completed'
GROUP BY PaymentType
ORDER BY Total DESC;

-- 12. Average transit time per delivery company (delivered shipments)
SELECT dc.Name AS DeliveryCompany, COUNT(*) AS Shipments, AVG(CAST(DATEDIFF(DAY, s.ShipDate, s.DeliveryDate) AS decimal(5,2))) AS AvgTransitDays
FROM dbo.Shipment s
JOIN dbo.DeliveryCompany dc ON dc.CompanyID = s.CompanyID
WHERE s.DeliveryDate IS NOT NULL
GROUP BY dc.Name
ORDER BY AvgTransitDays;

-- 13. Units in stock per warehouse
SELECT w.Name AS Warehouse, COUNT(*) AS Products, SUM(i.Quantity) AS Units, SUM(i.ReservedQty) AS Reserved
FROM dbo.Inventory i
JOIN dbo.Warehouse w ON w.WarehouseID = i.WarehouseID
GROUP BY w.Name
ORDER BY Units DESC;

-- 14. Cheapest, dearest and average price per category
SELECT c.Name AS Category, MIN(p.Price) AS Cheapest, MAX(p.Price) AS Dearest, AVG(p.Price) AS AvgPrice
FROM dbo.Product p
JOIN dbo.Category c ON c.CategoryID = p.CategoryID
GROUP BY c.Name
ORDER BY AvgPrice DESC, Category;

-- 15. Top five sales reps by revenue
SELECT TOP (5) e.FirstName + N' ' + e.LastName AS SalesRep, COUNT(*) AS Orders, SUM(h.Total) AS Revenue
FROM dbo.OrderHeader h
JOIN dbo.Employee e ON e.EmpID = h.SalesRepID
WHERE h.Status <> N'Cancelled'
GROUP BY e.FirstName, e.LastName
ORDER BY Revenue DESC;

-- 16. Campaigns: how many offers and the average discount
SELECT ca.Name AS Campaign, COUNT(*) AS Offers, AVG(o.DiscountRate) AS AvgDiscountPct
FROM dbo.CampaignOffer o
JOIN dbo.Campaign ca ON ca.CampaignID = o.CampaignID
GROUP BY ca.Name, ca.StartDate
ORDER BY ca.StartDate;
GO
