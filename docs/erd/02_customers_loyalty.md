# 2. Customers & Loyalty

Customers (individual or corporate), addresses, phones and loyalty accounts.

```mermaid
erDiagram
    Customer {
        int CustomerID PK
        varchar Email UK
        nvarchar Name
        date RegistrationDate
        char CustomerType
    }
    CustomerPhone {
        int CustomerID PK, FK
        varchar PhoneNumber PK
    }
    IndividualCustomer {
        int CustomerID PK, FK
        char CustomerType FK
        date BirthDate
    }
    CorporateCustomer {
        int CustomerID PK, FK
        char CustomerType FK
        nvarchar CompanyName
        varchar TaxNumber
        nvarchar Contact
    }
    LoyaltyAccount {
        varchar MembershipNo PK
        int CustomerID FK, UK
        date AccountDate
        nvarchar Level
        int Points
    }
    CustomerAddress {
        int CustomerID PK, FK
        int AddressNo PK
        nvarchar Street
        nvarchar City
    }
    Customer ||--o{ CustomerPhone : "CustomerID"
    Customer ||--o| IndividualCustomer : "CustomerID+CustomerType"
    Customer ||--o| CorporateCustomer : "CustomerID+CustomerType"
    Customer ||--o{ LoyaltyAccount : "CustomerID"
    Customer ||--o{ CustomerAddress : "CustomerID"
```

**Tables in this domain:** `Customer`, `CustomerPhone`, `IndividualCustomer`, `CorporateCustomer`, `LoyaltyAccount`, `CustomerAddress`.

Column details: [data dictionary](../data_dictionary.md) · [Back to index](README.md)
