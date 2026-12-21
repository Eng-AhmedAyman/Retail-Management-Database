# 6. Purchasing & Reviews

Purchase orders to suppliers and customer product reviews.

```mermaid
erDiagram
    PurchaseOrder {
        int PO_ID PK
        int SupplierID FK
        int EmployeeID FK
        int WarehouseID FK
        date CreationDate
        date ArrivalDate
        nvarchar Status
    }
    PurchaseOrderLine {
        int PO_ID PK, FK
        int LineNumber PK
        int ProductID FK
        int Quantity
        decimal UnitCost
    }
    ProductReview {
        int ReviewID PK
        int CustomerID FK
        int ProductID FK
        int Rating
        nvarchar Comment
        date ReviewDate
    }
    Customer {
        int CustomerID PK
    }
    Employee {
        int EmpID PK
    }
    Product {
        int ProductID PK
    }
    Supplier {
        int SupplierID PK
    }
    Warehouse {
        int WarehouseID PK
    }
    Supplier ||--o{ PurchaseOrder : "SupplierID"
    Employee ||--o{ PurchaseOrder : "EmployeeID"
    Warehouse ||--o{ PurchaseOrder : "WarehouseID"
    PurchaseOrder ||--o{ PurchaseOrderLine : "PO_ID"
    Product ||--o{ PurchaseOrderLine : "ProductID"
    Customer ||--o{ ProductReview : "CustomerID"
    Product ||--o{ ProductReview : "ProductID"
```

**Tables in this domain:** `PurchaseOrder`, `PurchaseOrderLine`, `ProductReview`.

**Referenced from other domains:** `Customer`, `Employee`, `Product`, `Supplier`, `Warehouse`.

Column details: [data dictionary](../data_dictionary.md) · [Back to index](README.md)
