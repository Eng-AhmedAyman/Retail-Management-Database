# 5. Payments & Shipping

Payments (cash, card, wallet, bank transfer), delivery companies, shipments and split shipment lines.

```mermaid
erDiagram
    Payment {
        int PaymentID PK
        int OrderID FK
        decimal Amount
        datetime2 PaymentDate
        nvarchar Status
        varchar PaymentType
    }
    PaymentCash {
        int PaymentID PK, FK
        varchar PaymentType FK
        nvarchar Receipt
    }
    PaymentCard {
        int PaymentID PK, FK
        varchar PaymentType FK
        varchar AuthCode
        char LastFour
    }
    PaymentBankTransfer {
        int PaymentID PK, FK
        varchar PaymentType FK
        nvarchar Bank
        varchar Reference
    }
    PaymentWallet {
        int PaymentID PK, FK
        varchar PaymentType FK
        nvarchar Provider
        varchar Reference
    }
    DeliveryCompany {
        int CompanyID PK
        nvarchar Name
    }
    Shipment {
        int ShipmentID PK
        int OrderID FK
        int CompanyID FK
        varchar TrackingNumber UK
        date ShipDate
        date DeliveryDate
        nvarchar Status
        nvarchar ShipToStreet
        nvarchar ShipToCity
        nvarchar ShipToPostalCode
        nvarchar ShipToCountry
    }
    ShipmentLine {
        int ShipmentID PK, FK
        int OrderID PK, FK
        int LineNumber PK, FK
        int ShippedQty
    }
    OrderHeader {
        int OrderID PK
    }
    OrderLine {
        int OrderID PK, FK
        int LineNumber PK
    }
    OrderHeader ||--o{ Payment : "OrderID"
    Payment ||--o| PaymentCash : "PaymentID+PaymentType"
    Payment ||--o| PaymentCard : "PaymentID+PaymentType"
    Payment ||--o| PaymentBankTransfer : "PaymentID+PaymentType"
    Payment ||--o| PaymentWallet : "PaymentID+PaymentType"
    OrderHeader ||--o{ Shipment : "OrderID"
    DeliveryCompany ||--o{ Shipment : "CompanyID"
    Shipment ||--o{ ShipmentLine : "ShipmentID+OrderID"
    OrderLine ||--o{ ShipmentLine : "OrderID+LineNumber"
```

**Tables in this domain:** `Payment`, `PaymentCash`, `PaymentCard`, `PaymentBankTransfer`, `PaymentWallet`, `DeliveryCompany`, `Shipment`, `ShipmentLine`.

**Referenced from other domains:** `OrderHeader`, `OrderLine`.

Column details: [data dictionary](../data_dictionary.md) · [Back to index](README.md)
