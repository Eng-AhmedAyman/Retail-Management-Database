# Data Dictionary

> Auto-generated from [`diagrams/schema.dbml`](../diagrams/schema.dbml): **45 tables**, **58 foreign keys**. Regenerate with `python scripts/generate_docs.py`. CHECK constraints are in the SQL scripts (see [`sql/02_constraints`](../sql/02_constraints); cross-row business rules are discussed in [`schema_review.md`](schema_review.md) and checked with verification queries).


## Organization & Employees


### `Branch`

| Column | Type | Constraints | References |
|---|---|---|---|
| BranchID | int | PK, IDENTITY |  |
| BranchCode | varchar(20) | NOT NULL, UNIQUE |  |
| Name | nvarchar(100) | NOT NULL |  |
| Address | nvarchar(250) |  |  |
| OpeningDate | date |  |  |

### `BranchPhone`  
Primary key: `(BranchID, PhoneNumber)`

| Column | Type | Constraints | References |
|---|---|---|---|
| BranchID | int | NOT NULL, PK (part) | Branch(BranchID) |
| PhoneNumber | varchar(25) | NOT NULL, PK (part) |  |

### `Department`  
Primary key: `(BranchID, DeptNumber)`

| Column | Type | Constraints | References |
|---|---|---|---|
| BranchID | int | NOT NULL, PK (part) | Branch(BranchID) |
| DeptNumber | int | NOT NULL, PK (part) |  |
| Name | nvarchar(80) | NOT NULL |  |
| ManagerEmpID | int |  | Employee(EmpID) |

### `Employee`  
Unique: `(EmpID, EmploymentType)`

| Column | Type | Constraints | References |
|---|---|---|---|
| EmpID | int | PK, IDENTITY |  |
| NationalID | varchar(30) | NOT NULL, UNIQUE |  |
| FirstName | nvarchar(80) | NOT NULL |  |
| LastName | nvarchar(80) | NOT NULL |  |
| BirthDate | date |  |  |
| Gender | nvarchar(20) |  |  |
| HireDate | date |  |  |
| Address | nvarchar(250) |  |  |
| BranchID | int | NOT NULL | Department(BranchID, DeptNumber) |
| DeptNumber | int | NOT NULL | Department(BranchID, DeptNumber) |
| SupervisorEmpID | int |  | Employee(EmpID) |
| EmploymentType | char(2) | NOT NULL |  |

### `EmployeePhone`  
Primary key: `(EmpID, PhoneNumber)`

| Column | Type | Constraints | References |
|---|---|---|---|
| EmpID | int | NOT NULL, PK (part) | Employee(EmpID) |
| PhoneNumber | varchar(25) | NOT NULL, PK (part) |  |

### `Dependent`  
Primary key: `(EmpID, DependentName)`

| Column | Type | Constraints | References |
|---|---|---|---|
| EmpID | int | NOT NULL, PK (part) | Employee(EmpID) |
| DependentName | nvarchar(120) | NOT NULL, PK (part) |  |
| BirthDate | date |  |  |
| Gender | nvarchar(20) |  |  |
| Relationship | nvarchar(50) |  |  |

### `FullTimeEmployee`

| Column | Type | Constraints | References |
|---|---|---|---|
| EmpID | int | PK | Employee(EmpID, EmploymentType) |
| EmploymentType | char(2) | NOT NULL, DEFAULT 'FT' | Employee(EmpID, EmploymentType) |
| Salary | decimal(12,2) | NOT NULL |  |
| Allowance | decimal(12,2) |  |  |
| LeaveBalance | int |  |  |

### `PartTimeEmployee`

| Column | Type | Constraints | References |
|---|---|---|---|
| EmpID | int | PK | Employee(EmpID, EmploymentType) |
| EmploymentType | char(2) | NOT NULL, DEFAULT 'PT' | Employee(EmpID, EmploymentType) |
| HourlyRate | decimal(10,2) | NOT NULL |  |
| WeeklyHours | decimal(5,2) |  |  |

### `ContractEmployee`

| Column | Type | Constraints | References |
|---|---|---|---|
| EmpID | int | PK | Employee(EmpID, EmploymentType) |
| EmploymentType | char(2) | NOT NULL, DEFAULT 'CT' | Employee(EmpID, EmploymentType) |
| StartDate | date |  |  |
| EndDate | date |  |  |
| ContractValue | decimal(12,2) |  |  |

### `SalesRep`

| Column | Type | Constraints | References |
|---|---|---|---|
| EmpID | int | PK | Employee(EmpID) |
| Commission | decimal(5,2) |  |  |

### `TechSupport`

| Column | Type | Constraints | References |
|---|---|---|---|
| EmpID | int | PK | Employee(EmpID) |
| Specialization | nvarchar(120) |  |  |

## Customers & Loyalty


### `Customer`  
Unique: `(CustomerID, CustomerType)`

| Column | Type | Constraints | References |
|---|---|---|---|
| CustomerID | int | PK, IDENTITY |  |
| Email | varchar(254) | NOT NULL, UNIQUE |  |
| Name | nvarchar(150) | NOT NULL |  |
| RegistrationDate | date |  |  |
| CustomerType | char(1) | NOT NULL |  |

### `CustomerPhone`  
Primary key: `(CustomerID, PhoneNumber)`

| Column | Type | Constraints | References |
|---|---|---|---|
| CustomerID | int | NOT NULL, PK (part) | Customer(CustomerID) |
| PhoneNumber | varchar(25) | NOT NULL, PK (part) |  |

### `IndividualCustomer`

| Column | Type | Constraints | References |
|---|---|---|---|
| CustomerID | int | PK | Customer(CustomerID, CustomerType) |
| CustomerType | char(1) | NOT NULL, DEFAULT 'I' | Customer(CustomerID, CustomerType) |
| BirthDate | date |  |  |

### `CorporateCustomer`

| Column | Type | Constraints | References |
|---|---|---|---|
| CustomerID | int | PK | Customer(CustomerID, CustomerType) |
| CustomerType | char(1) | NOT NULL, DEFAULT 'C' | Customer(CustomerID, CustomerType) |
| CompanyName | nvarchar(150) | NOT NULL |  |
| TaxNumber | varchar(40) |  |  |
| Contact | nvarchar(120) |  |  |

### `LoyaltyAccount`

| Column | Type | Constraints | References |
|---|---|---|---|
| MembershipNo | varchar(30) | PK |  |
| CustomerID | int | NOT NULL, UNIQUE | Customer(CustomerID) |
| AccountDate | date |  |  |
| Level | nvarchar(30) |  |  |
| Points | int | NOT NULL, DEFAULT 0 |  |

### `CustomerAddress`  
Primary key: `(CustomerID, AddressNo)`

| Column | Type | Constraints | References |
|---|---|---|---|
| CustomerID | int | NOT NULL, PK (part) | Customer(CustomerID) |
| AddressNo | int | NOT NULL, PK (part) |  |
| Street | nvarchar(200) | NOT NULL |  |
| City | nvarchar(100) | NOT NULL |  |

## Products, Suppliers & Audit


### `Supplier`

| Column | Type | Constraints | References |
|---|---|---|---|
| SupplierID | int | PK, IDENTITY |  |
| CompanyName | nvarchar(150) | NOT NULL |  |
| TaxNumber | varchar(40) | UNIQUE |  |
| Email | varchar(254) |  |  |
| Address | nvarchar(250) |  |  |

### `SupplierPhone`  
Primary key: `(SupplierID, PhoneNumber)`

| Column | Type | Constraints | References |
|---|---|---|---|
| SupplierID | int | NOT NULL, PK (part) | Supplier(SupplierID) |
| PhoneNumber | varchar(25) | NOT NULL, PK (part) |  |

### `Product`

| Column | Type | Constraints | References |
|---|---|---|---|
| ProductID | int | PK, IDENTITY |  |
| SKU | varchar(50) | NOT NULL, UNIQUE |  |
| Name | nvarchar(150) | NOT NULL |  |
| Description | nvarchar(500) |  |  |
| Price | decimal(12,2) | NOT NULL |  |
| Weight | decimal(10,3) |  |  |
| Status | nvarchar(30) |  |  |
| CategoryID | int | NOT NULL | Category(CategoryID) |

### `Category`

| Column | Type | Constraints | References |
|---|---|---|---|
| CategoryID | int | PK, IDENTITY |  |
| Name | nvarchar(100) | NOT NULL |  |
| ParentCategoryID | int |  | Category(CategoryID) |

### `SupplyAgreement`  
Unique: `(SupplierID, ProductID, AgreementDate)`

| Column | Type | Constraints | References |
|---|---|---|---|
| AgreementID | int | PK, IDENTITY |  |
| SupplierID | int | NOT NULL | Supplier(SupplierID) |
| ProductID | int | NOT NULL | Product(ProductID) |
| AgreementPrice | decimal(12,2) | NOT NULL |  |
| MinQuantity | int |  |  |
| LeadTime | int |  |  |
| AgreementDate | date |  |  |

### `Audit`

| Column | Type | Constraints | References |
|---|---|---|---|
| AuditID | int | PK, IDENTITY |  |
| AgreementID | int | NOT NULL | SupplyAgreement(AgreementID) |
| AuditorEmpID | int | NOT NULL | Employee(EmpID) |
| AuditDate | date | NOT NULL |  |
| Score | decimal(5,2) |  |  |
| Comments | nvarchar(1000) |  |  |
| ApprovalStatus | nvarchar(30) |  |  |

### `ProductComponent`  
Primary key: `(ProductID, ComponentProductID)`

| Column | Type | Constraints | References |
|---|---|---|---|
| ProductID | int | NOT NULL, PK (part) | Product(ProductID) |
| ComponentProductID | int | NOT NULL, PK (part) | Product(ProductID) |
| ComponentQty | decimal(10,3) | NOT NULL |  |

## Inventory & Sales


### `OrderHeader`

| Column | Type | Constraints | References |
|---|---|---|---|
| OrderID | int | PK, IDENTITY |  |
| CustomerID | int | NOT NULL | Customer(CustomerID) |
| SalesRepID | int | NOT NULL | SalesRep(EmpID) |
| BranchID | int | NOT NULL | Branch(BranchID) |
| OrderDate | datetime2 | NOT NULL |  |
| Status | nvarchar(30) |  |  |
| Channel | nvarchar(30) |  |  |
| Subtotal | decimal(12,2) |  |  |
| Total | decimal(12,2) |  |  |

### `OrderLine`  
Primary key: `(OrderID, LineNumber)`  
Unique: `(OrderID, LineNumber, ProductID)`

| Column | Type | Constraints | References |
|---|---|---|---|
| OrderID | int | NOT NULL, PK (part) | OrderHeader(OrderID) |
| LineNumber | int | NOT NULL, PK (part) |  |
| ProductID | int | NOT NULL | Product(ProductID) |
| Quantity | int | NOT NULL |  |
| SalePrice | decimal(12,2) | NOT NULL |  |
| Discount | decimal(5,2) |  |  |

### `Warehouse`

| Column | Type | Constraints | References |
|---|---|---|---|
| WarehouseID | int | PK, IDENTITY |  |
| Name | nvarchar(120) | NOT NULL |  |
| Location | nvarchar(250) |  |  |
| Capacity | int |  |  |
| BranchID | int | NOT NULL | Branch(BranchID) |

### `Inventory`  
Primary key: `(WarehouseID, ProductID)`

| Column | Type | Constraints | References |
|---|---|---|---|
| WarehouseID | int | NOT NULL, PK (part) | Warehouse(WarehouseID) |
| ProductID | int | NOT NULL, PK (part) | Product(ProductID) |
| Quantity | int | NOT NULL, DEFAULT 0 |  |
| ReservedQty | int | NOT NULL, DEFAULT 0 |  |
| ReorderLevel | int |  |  |
| UpdateDate | datetime2 |  |  |

### `StockReservation`  
Primary key: `(OrderID, LineNumber, WarehouseID)`

| Column | Type | Constraints | References |
|---|---|---|---|
| OrderID | int | NOT NULL, PK (part) | OrderLine(OrderID, LineNumber, ProductID) |
| LineNumber | int | NOT NULL, PK (part) | OrderLine(OrderID, LineNumber, ProductID) |
| WarehouseID | int | NOT NULL, PK (part) | Inventory(WarehouseID, ProductID) |
| ProductID | int | NOT NULL | OrderLine(OrderID, LineNumber, ProductID), Inventory(WarehouseID, ProductID) |
| Quantity | int | NOT NULL |  |

## Payments & Shipping


### `Payment`  
Unique: `(PaymentID, PaymentType)`

| Column | Type | Constraints | References |
|---|---|---|---|
| PaymentID | int | PK, IDENTITY |  |
| OrderID | int | NOT NULL | OrderHeader(OrderID) |
| Amount | decimal(12,2) | NOT NULL |  |
| PaymentDate | datetime2 |  |  |
| Status | nvarchar(30) |  |  |
| PaymentType | varchar(10) | NOT NULL |  |

### `PaymentCash`

| Column | Type | Constraints | References |
|---|---|---|---|
| PaymentID | int | PK | Payment(PaymentID, PaymentType) |
| PaymentType | varchar(10) | NOT NULL, DEFAULT 'CASH' | Payment(PaymentID, PaymentType) |
| Receipt | nvarchar(300) |  |  |

### `PaymentCard`

| Column | Type | Constraints | References |
|---|---|---|---|
| PaymentID | int | PK | Payment(PaymentID, PaymentType) |
| PaymentType | varchar(10) | NOT NULL, DEFAULT 'CARD' | Payment(PaymentID, PaymentType) |
| AuthCode | varchar(100) |  |  |
| LastFour | char(4) |  |  |

### `PaymentBankTransfer`

| Column | Type | Constraints | References |
|---|---|---|---|
| PaymentID | int | PK | Payment(PaymentID, PaymentType) |
| PaymentType | varchar(10) | NOT NULL, DEFAULT 'BANK' | Payment(PaymentID, PaymentType) |
| Bank | nvarchar(100) |  |  |
| Reference | varchar(100) |  |  |

### `PaymentWallet`

| Column | Type | Constraints | References |
|---|---|---|---|
| PaymentID | int | PK | Payment(PaymentID, PaymentType) |
| PaymentType | varchar(10) | NOT NULL, DEFAULT 'WALLET' | Payment(PaymentID, PaymentType) |
| Provider | nvarchar(100) |  |  |
| Reference | varchar(100) |  |  |

### `DeliveryCompany`

| Column | Type | Constraints | References |
|---|---|---|---|
| CompanyID | int | PK, IDENTITY |  |
| Name | nvarchar(150) | NOT NULL |  |

### `Shipment`  
Unique: `(ShipmentID, OrderID)`

| Column | Type | Constraints | References |
|---|---|---|---|
| ShipmentID | int | PK, IDENTITY |  |
| OrderID | int | NOT NULL | OrderHeader(OrderID) |
| CompanyID | int | NOT NULL | DeliveryCompany(CompanyID) |
| TrackingNumber | varchar(100) | UNIQUE |  |
| ShipDate | date |  |  |
| DeliveryDate | date |  |  |
| Status | nvarchar(30) |  |  |
| ShipToStreet | nvarchar(200) | NOT NULL |  |
| ShipToCity | nvarchar(100) | NOT NULL |  |
| ShipToPostalCode | nvarchar(20) |  |  |
| ShipToCountry | nvarchar(100) |  |  |

### `ShipmentLine`  
Primary key: `(ShipmentID, OrderID, LineNumber)`

| Column | Type | Constraints | References |
|---|---|---|---|
| ShipmentID | int | NOT NULL, PK (part) | Shipment(ShipmentID, OrderID) |
| OrderID | int | NOT NULL, PK (part) | Shipment(ShipmentID, OrderID), OrderLine(OrderID, LineNumber) |
| LineNumber | int | NOT NULL, PK (part) | OrderLine(OrderID, LineNumber) |
| ShippedQty | int | NOT NULL |  |

## Purchasing & Reviews


### `PurchaseOrder`

| Column | Type | Constraints | References |
|---|---|---|---|
| PO_ID | int | PK, IDENTITY |  |
| SupplierID | int | NOT NULL | Supplier(SupplierID) |
| EmployeeID | int | NOT NULL | Employee(EmpID) |
| WarehouseID | int | NOT NULL | Warehouse(WarehouseID) |
| CreationDate | date | NOT NULL |  |
| ArrivalDate | date |  |  |
| Status | nvarchar(30) |  |  |

### `PurchaseOrderLine`  
Primary key: `(PO_ID, LineNumber)`

| Column | Type | Constraints | References |
|---|---|---|---|
| PO_ID | int | NOT NULL, PK (part) | PurchaseOrder(PO_ID) |
| LineNumber | int | NOT NULL, PK (part) |  |
| ProductID | int | NOT NULL | Product(ProductID) |
| Quantity | int | NOT NULL |  |
| UnitCost | decimal(12,2) | NOT NULL |  |

### `ProductReview`  
Unique: `(CustomerID, ProductID)`

| Column | Type | Constraints | References |
|---|---|---|---|
| ReviewID | int | PK, IDENTITY |  |
| CustomerID | int | NOT NULL | Customer(CustomerID) |
| ProductID | int | NOT NULL | Product(ProductID) |
| Rating | int | NOT NULL |  |
| Comment | nvarchar(1000) |  |  |
| ReviewDate | date |  |  |

## Promotions & Training


### `Campaign`

| Column | Type | Constraints | References |
|---|---|---|---|
| CampaignID | int | PK, IDENTITY |  |
| Name | nvarchar(150) | NOT NULL |  |
| StartDate | date | NOT NULL |  |
| EndDate | date | NOT NULL |  |
| Description | nvarchar(500) |  |  |

### `CampaignOffer`  
Primary key: `(CampaignID, ProductID, BranchID)`

| Column | Type | Constraints | References |
|---|---|---|---|
| CampaignID | int | NOT NULL, PK (part) | Campaign(CampaignID) |
| ProductID | int | NOT NULL, PK (part) | Product(ProductID) |
| BranchID | int | NOT NULL, PK (part) | Branch(BranchID) |
| DiscountRate | decimal(5,2) | NOT NULL |  |

### `Course`

| Column | Type | Constraints | References |
|---|---|---|---|
| CourseID | int | PK, IDENTITY |  |
| Title | nvarchar(150) | NOT NULL |  |
| Duration | int |  |  |
| Description | nvarchar(500) |  |  |

### `Enrollment`

| Column | Type | Constraints | References |
|---|---|---|---|
| EnrollmentID | int | PK, IDENTITY |  |
| EmployeeID | int | NOT NULL | Employee(EmpID) |
| CourseID | int | NOT NULL | Course(CourseID) |
| StartDate | date |  |  |
| EndDate | date |  |  |
| Score | decimal(5,2) |  |  |
| Status | nvarchar(30) |  |  |

### `Certificate`

| Column | Type | Constraints | References |
|---|---|---|---|
| CertificateNo | varchar(50) | PK |  |
| EnrollmentID | int | NOT NULL, UNIQUE | Enrollment(EnrollmentID) |
| IssueDate | date | NOT NULL |  |
