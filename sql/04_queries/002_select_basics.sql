/* ============================================================
   SELECT basics: projection, filtering, sorting, expressions, functions.
   ============================================================ */
USE RetailDB;
GO

-- 1. All branches
SELECT * FROM dbo.Branch;

-- 2. Products that cost more than 10,000, most expensive first
SELECT ProductID, Name, Price
FROM dbo.Product
WHERE Price > 10000
ORDER BY Price DESC;

-- 3. The five cheapest active products
SELECT TOP (5) Name, Price
FROM dbo.Product
WHERE Status = N'Active'
ORDER BY Price ASC;

-- 4. In which cities do our customers live? (DISTINCT)
SELECT DISTINCT City
FROM dbo.CustomerAddress
ORDER BY City;

-- 5. Customers whose name starts with "A" (LIKE)
SELECT CustomerID, Name, Email
FROM dbo.Customer
WHERE Name LIKE N'A%';

-- 6. Products priced between 1,000 and 5,000 (BETWEEN)
SELECT Name, Price
FROM dbo.Product
WHERE Price BETWEEN 1000 AND 5000
ORDER BY Price;

-- 7. Employees of branch 1 hired in 2022 or later (AND)
SELECT EmpID, FirstName, LastName, HireDate
FROM dbo.Employee
WHERE BranchID = 1 AND HireDate >= '2022-01-01'
ORDER BY HireDate;

-- 8. Orders that are still open (IN)
SELECT OrderID, OrderDate, Status, Total
FROM dbo.OrderHeader
WHERE Status IN (N'Pending', N'Confirmed')
ORDER BY OrderDate;

-- 9. Shipments that have not been delivered yet (IS NULL)
SELECT ShipmentID, OrderID, ShipDate, Status
FROM dbo.Shipment
WHERE DeliveryDate IS NULL;

-- 10. Price bands with CASE
SELECT Name, Price,
       CASE WHEN Price < 1500  THEN N'Budget'
            WHEN Price < 10000 THEN N'Mid-range'
            ELSE N'Premium' END AS PriceBand
FROM dbo.Product
ORDER BY Price;

-- 11. Employee full name and approximate age (string concatenation and a date function)
SELECT EmpID,
       FirstName + N' ' + LastName AS FullName,
       DATEDIFF(YEAR, BirthDate, '2026-12-19') AS Age
FROM dbo.Employee
ORDER BY Age DESC;

-- 12. Orders placed in the last quarter of 2026 (YEAR / MONTH)
SELECT OrderID, OrderDate, Total
FROM dbo.OrderHeader
WHERE YEAR(OrderDate) = 2026 AND MONTH(OrderDate) >= 10
ORDER BY OrderDate;

-- 13. String functions on the SKU
SELECT SKU, LEFT(SKU, 2) AS CategoryCode, LEN(SKU) AS SkuLength, LOWER(Name) AS LowerName
FROM dbo.Product;

-- 14. Calculated column: the amount of every line of order 1 after discount
SELECT OrderID, LineNumber, Quantity, SalePrice, Discount,
       ROUND(Quantity * SalePrice * (100 - Discount) / 100.0, 2) AS LineTotal
FROM dbo.OrderLine
WHERE OrderID = 1;

-- 15. Employees sorted by last name then first name
SELECT LastName, FirstName, HireDate
FROM dbo.Employee
ORDER BY LastName, FirstName;
GO
