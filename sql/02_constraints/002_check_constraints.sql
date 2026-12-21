/* ============================================================
   CHECK constraints: domains, ranges, date order, discriminators.
   Rules that span several rows or tables (totals, stock, shipments, cycles) are NOT checked here;
   they are respected by the sample data and checked by sql/04_queries/001_verify_load.sql,
   but are not enforced automatically in this fundamentals edition.
   ============================================================ */
USE RetailDB;
GO

-- ===== Organization & Employees =====
ALTER TABLE dbo.Branch ADD CONSTRAINT CK_Branch_Code CHECK (LEN(LTRIM(RTRIM(BranchCode))) > 0);

ALTER TABLE dbo.Employee ADD
    CONSTRAINT CK_Employee_Type       CHECK (EmploymentType IN ('FT','PT','CT')),
    CONSTRAINT CK_Employee_Gender     CHECK (Gender IS NULL OR Gender IN (N'Male', N'Female')),
    CONSTRAINT CK_Employee_NoSelfSup  CHECK (SupervisorEmpID IS NULL OR SupervisorEmpID <> EmpID),
    CONSTRAINT CK_Employee_MinAge     CHECK (BirthDate IS NULL OR HireDate IS NULL OR HireDate >= DATEADD(YEAR, 16, BirthDate));

ALTER TABLE dbo.Dependent ADD
    CONSTRAINT CK_Dependent_Gender    CHECK (Gender IS NULL OR Gender IN (N'Male', N'Female'));

ALTER TABLE dbo.FullTimeEmployee ADD
    CONSTRAINT CK_FullTime_Type       CHECK (EmploymentType = 'FT'),
    CONSTRAINT CK_FullTime_Salary     CHECK (Salary > 0),
    CONSTRAINT CK_FullTime_Allowance  CHECK (Allowance IS NULL OR Allowance >= 0),
    CONSTRAINT CK_FullTime_Leave      CHECK (LeaveBalance IS NULL OR LeaveBalance >= 0);

ALTER TABLE dbo.PartTimeEmployee ADD
    CONSTRAINT CK_PartTime_Type       CHECK (EmploymentType = 'PT'),
    CONSTRAINT CK_PartTime_Rate       CHECK (HourlyRate > 0),
    CONSTRAINT CK_PartTime_Hours      CHECK (WeeklyHours IS NULL OR (WeeklyHours > 0 AND WeeklyHours <= 40));

ALTER TABLE dbo.ContractEmployee ADD
    CONSTRAINT CK_Contract_Type       CHECK (EmploymentType = 'CT'),
    CONSTRAINT CK_Contract_Dates      CHECK (EndDate IS NULL OR StartDate IS NULL OR EndDate >= StartDate),
    CONSTRAINT CK_Contract_Value      CHECK (ContractValue IS NULL OR ContractValue >= 0);

ALTER TABLE dbo.SalesRep ADD
    CONSTRAINT CK_SalesRep_Commission CHECK (Commission IS NULL OR (Commission >= 0 AND Commission <= 100));

-- ===== Customers & Loyalty =====
ALTER TABLE dbo.Customer ADD
    CONSTRAINT CK_Customer_Type       CHECK (CustomerType IN ('I','C')),
    CONSTRAINT CK_Customer_Email      CHECK (Email LIKE '_%@_%._%');

ALTER TABLE dbo.IndividualCustomer ADD CONSTRAINT CK_Individual_Type CHECK (CustomerType = 'I');
ALTER TABLE dbo.CorporateCustomer  ADD CONSTRAINT CK_Corporate_Type  CHECK (CustomerType = 'C');

ALTER TABLE dbo.LoyaltyAccount ADD
    CONSTRAINT CK_Loyalty_Points      CHECK (Points >= 0),
    CONSTRAINT CK_Loyalty_Level       CHECK (Level IS NULL OR Level IN (N'Bronze', N'Silver', N'Gold', N'Platinum'));

ALTER TABLE dbo.CustomerAddress ADD CONSTRAINT CK_CustAddr_No CHECK (AddressNo > 0);

-- ===== Products, Suppliers & Audit =====
ALTER TABLE dbo.Product ADD
    CONSTRAINT CK_Product_Price       CHECK (Price >= 0),
    CONSTRAINT CK_Product_Weight      CHECK (Weight IS NULL OR Weight >= 0),
    CONSTRAINT CK_Product_Status      CHECK (Status IS NULL OR Status IN (N'Active', N'Draft', N'Discontinued'));

ALTER TABLE dbo.Category ADD CONSTRAINT CK_Category_NoSelfParent CHECK (ParentCategoryID IS NULL OR ParentCategoryID <> CategoryID);

ALTER TABLE dbo.SupplyAgreement ADD
    CONSTRAINT CK_Agreement_Price     CHECK (AgreementPrice >= 0),
    CONSTRAINT CK_Agreement_MinQty    CHECK (MinQuantity IS NULL OR MinQuantity > 0),
    CONSTRAINT CK_Agreement_LeadTime  CHECK (LeadTime IS NULL OR LeadTime >= 0);

ALTER TABLE dbo.Audit ADD
    CONSTRAINT CK_Audit_Score         CHECK (Score IS NULL OR (Score >= 0 AND Score <= 100)),
    CONSTRAINT CK_Audit_Status        CHECK (ApprovalStatus IS NULL OR ApprovalStatus IN (N'Pending', N'Approved', N'Rejected'));

ALTER TABLE dbo.ProductComponent ADD
    CONSTRAINT CK_Component_NoSelf    CHECK (ProductID <> ComponentProductID),
    CONSTRAINT CK_Component_Qty       CHECK (ComponentQty > 0);

-- ===== Inventory & Sales =====
ALTER TABLE dbo.OrderHeader ADD
    CONSTRAINT CK_Order_Status        CHECK (Status IS NULL OR Status IN (N'Pending', N'Confirmed', N'Paid', N'Shipped', N'Delivered', N'Cancelled')),
    CONSTRAINT CK_Order_Channel       CHECK (Channel IS NULL OR Channel IN (N'In-Store', N'Online', N'Phone')),
    CONSTRAINT CK_Order_Amounts       CHECK ((Subtotal IS NULL OR Subtotal >= 0) AND (Total IS NULL OR Total >= 0));

ALTER TABLE dbo.OrderLine ADD
    CONSTRAINT CK_OrderLine_LineNo    CHECK (LineNumber > 0),
    CONSTRAINT CK_OrderLine_Qty       CHECK (Quantity > 0),
    CONSTRAINT CK_OrderLine_Price     CHECK (SalePrice >= 0),
    CONSTRAINT CK_OrderLine_Discount  CHECK (Discount IS NULL OR (Discount >= 0 AND Discount <= 100));

ALTER TABLE dbo.Warehouse ADD CONSTRAINT CK_Warehouse_Capacity CHECK (Capacity IS NULL OR Capacity > 0);

ALTER TABLE dbo.Inventory ADD
    CONSTRAINT CK_Inventory_Qty       CHECK (Quantity >= 0),
    CONSTRAINT CK_Inventory_Reserved  CHECK (ReservedQty >= 0 AND ReservedQty <= Quantity),
    CONSTRAINT CK_Inventory_Reorder   CHECK (ReorderLevel IS NULL OR ReorderLevel >= 0);

ALTER TABLE dbo.StockReservation ADD CONSTRAINT CK_Reservation_Qty CHECK (Quantity > 0);

-- ===== Payments & Shipping =====
ALTER TABLE dbo.Payment ADD
    CONSTRAINT CK_Payment_Amount      CHECK (Amount > 0),
    CONSTRAINT CK_Payment_Status      CHECK (Status IS NULL OR Status IN (N'Pending', N'Completed', N'Failed', N'Refunded')),
    CONSTRAINT CK_Payment_Type        CHECK (PaymentType IN ('CASH','CARD','BANK','WALLET'));

ALTER TABLE dbo.PaymentCash         ADD CONSTRAINT CK_PayCash_Type   CHECK (PaymentType = 'CASH');
ALTER TABLE dbo.PaymentCard         ADD CONSTRAINT CK_PayCard_Type   CHECK (PaymentType = 'CARD'),
                                        CONSTRAINT CK_PayCard_Last4  CHECK (LastFour IS NULL OR LastFour LIKE '[0-9][0-9][0-9][0-9]');
ALTER TABLE dbo.PaymentBankTransfer ADD CONSTRAINT CK_PayBank_Type   CHECK (PaymentType = 'BANK');
ALTER TABLE dbo.PaymentWallet       ADD CONSTRAINT CK_PayWallet_Type CHECK (PaymentType = 'WALLET');

ALTER TABLE dbo.Shipment ADD
    CONSTRAINT CK_Shipment_Dates      CHECK (DeliveryDate IS NULL OR ShipDate IS NULL OR DeliveryDate >= ShipDate),
    CONSTRAINT CK_Shipment_Status     CHECK (Status IS NULL OR Status IN (N'Preparing', N'Shipped', N'Delivered', N'Returned'));

ALTER TABLE dbo.ShipmentLine ADD CONSTRAINT CK_ShipLine_Qty CHECK (ShippedQty > 0);

-- ===== Purchasing & Reviews =====
ALTER TABLE dbo.PurchaseOrder ADD
    CONSTRAINT CK_PO_Dates            CHECK (ArrivalDate IS NULL OR ArrivalDate >= CreationDate),
    CONSTRAINT CK_PO_Status           CHECK (Status IS NULL OR Status IN (N'Draft', N'Ordered', N'Received', N'Cancelled'));

ALTER TABLE dbo.PurchaseOrderLine ADD
    CONSTRAINT CK_POLine_LineNo       CHECK (LineNumber > 0),
    CONSTRAINT CK_POLine_Qty          CHECK (Quantity > 0),
    CONSTRAINT CK_POLine_Cost         CHECK (UnitCost >= 0);

ALTER TABLE dbo.ProductReview ADD CONSTRAINT CK_Review_Rating CHECK (Rating BETWEEN 1 AND 5);

-- ===== Promotions & Training =====
ALTER TABLE dbo.Campaign ADD CONSTRAINT CK_Campaign_Dates CHECK (EndDate >= StartDate);

ALTER TABLE dbo.CampaignOffer ADD CONSTRAINT CK_Offer_Rate CHECK (DiscountRate > 0 AND DiscountRate <= 100);

ALTER TABLE dbo.Course ADD CONSTRAINT CK_Course_Duration CHECK (Duration IS NULL OR Duration > 0);

ALTER TABLE dbo.Enrollment ADD
    CONSTRAINT CK_Enroll_Dates        CHECK (EndDate IS NULL OR StartDate IS NULL OR EndDate >= StartDate),
    CONSTRAINT CK_Enroll_Score        CHECK (Score IS NULL OR (Score >= 0 AND Score <= 100)),
    CONSTRAINT CK_Enroll_Status       CHECK (Status IS NULL OR Status IN (N'Enrolled', N'Completed', N'Dropped', N'Failed'));
GO
