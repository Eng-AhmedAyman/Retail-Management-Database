# 3. Products, Suppliers & Audit

Product catalog with categories and bill of materials, suppliers, supply agreements and audits.

```mermaid
erDiagram
    Supplier {
        int SupplierID PK
        nvarchar CompanyName
        varchar TaxNumber UK
        varchar Email
        nvarchar Address
    }
    SupplierPhone {
        int SupplierID PK, FK
        varchar PhoneNumber PK
    }
    Product {
        int ProductID PK
        varchar SKU UK
        nvarchar Name
        nvarchar Description
        decimal Price
        decimal Weight
        nvarchar Status
        int CategoryID FK
    }
    Category {
        int CategoryID PK
        nvarchar Name
        int ParentCategoryID FK
    }
    SupplyAgreement {
        int AgreementID PK
        int SupplierID FK
        int ProductID FK
        decimal AgreementPrice
        int MinQuantity
        int LeadTime
        date AgreementDate
    }
    Audit {
        int AuditID PK
        int AgreementID FK
        int AuditorEmpID FK
        date AuditDate
        decimal Score
        nvarchar Comments
        nvarchar ApprovalStatus
    }
    ProductComponent {
        int ProductID PK, FK
        int ComponentProductID PK, FK
        decimal ComponentQty
    }
    Employee {
        int EmpID PK
    }
    Supplier ||--o{ SupplierPhone : "SupplierID"
    Category ||--o{ Product : "CategoryID"
    Category |o--o{ Category : "ParentCategoryID"
    Supplier ||--o{ SupplyAgreement : "SupplierID"
    Product ||--o{ SupplyAgreement : "ProductID"
    SupplyAgreement ||--o{ Audit : "AgreementID"
    Employee ||--o{ Audit : "AuditorEmpID"
    Product ||--o{ ProductComponent : "ProductID"
    Product ||--o{ ProductComponent : "ComponentProductID"
```

**Tables in this domain:** `Supplier`, `SupplierPhone`, `Product`, `Category`, `SupplyAgreement`, `Audit`, `ProductComponent`.

**Referenced from other domains:** `Employee`.

Column details: [data dictionary](../data_dictionary.md) · [Back to index](README.md)
