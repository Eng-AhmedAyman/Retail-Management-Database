# 4. Inventory & Sales

Warehouses, stock levels, sales orders with their lines, and the stock reserved for open orders.

```mermaid
erDiagram
    OrderHeader {
        int OrderID PK
        int CustomerID FK
        int SalesRepID FK
        int BranchID FK
        datetime2 OrderDate
        nvarchar Status
        nvarchar Channel
        decimal Subtotal
        decimal Total
    }
    OrderLine {
        int OrderID PK, FK
        int LineNumber PK
        int ProductID FK
        int Quantity
        decimal SalePrice
        decimal Discount
    }
    Warehouse {
        int WarehouseID PK
        nvarchar Name
        nvarchar Location
        int Capacity
        int BranchID FK
    }
    Inventory {
        int WarehouseID PK, FK
        int ProductID PK, FK
        int Quantity
        int ReservedQty
        int ReorderLevel
        datetime2 UpdateDate
    }
    StockReservation {
        int OrderID PK, FK
        int LineNumber PK, FK
        int WarehouseID PK, FK
        int ProductID FK
        int Quantity
    }
    Branch {
        int BranchID PK
    }
    Customer {
        int CustomerID PK
    }
    Product {
        int ProductID PK
    }
    SalesRep {
        int EmpID PK, FK
    }
    Customer ||--o{ OrderHeader : "CustomerID"
    SalesRep ||--o{ OrderHeader : "SalesRepID"
    Branch ||--o{ OrderHeader : "BranchID"
    OrderHeader ||--o{ OrderLine : "OrderID"
    Product ||--o{ OrderLine : "ProductID"
    Branch ||--o{ Warehouse : "BranchID"
    Warehouse ||--o{ Inventory : "WarehouseID"
    Product ||--o{ Inventory : "ProductID"
    OrderLine ||--o{ StockReservation : "OrderID+LineNumber+ProductID"
    Inventory ||--o{ StockReservation : "WarehouseID+ProductID"
```

**Tables in this domain:** `OrderHeader`, `OrderLine`, `Warehouse`, `Inventory`, `StockReservation`.

**Referenced from other domains:** `Branch`, `Customer`, `Product`, `SalesRep`.

Column details: [data dictionary](../data_dictionary.md) · [Back to index](README.md)
