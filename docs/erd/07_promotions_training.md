# 7. Promotions & Training

Campaigns and offers per branch, training courses, enrollments and certificates.

```mermaid
erDiagram
    Campaign {
        int CampaignID PK
        nvarchar Name
        date StartDate
        date EndDate
        nvarchar Description
    }
    CampaignOffer {
        int CampaignID PK, FK
        int ProductID PK, FK
        int BranchID PK, FK
        decimal DiscountRate
    }
    Course {
        int CourseID PK
        nvarchar Title
        int Duration
        nvarchar Description
    }
    Enrollment {
        int EnrollmentID PK
        int EmployeeID FK
        int CourseID FK
        date StartDate
        date EndDate
        decimal Score
        nvarchar Status
    }
    Certificate {
        varchar CertificateNo PK
        int EnrollmentID FK, UK
        date IssueDate
    }
    Branch {
        int BranchID PK
    }
    Employee {
        int EmpID PK
    }
    Product {
        int ProductID PK
    }
    Campaign ||--o{ CampaignOffer : "CampaignID"
    Product ||--o{ CampaignOffer : "ProductID"
    Branch ||--o{ CampaignOffer : "BranchID"
    Employee ||--o{ Enrollment : "EmployeeID"
    Course ||--o{ Enrollment : "CourseID"
    Enrollment ||--o{ Certificate : "EnrollmentID"
```

**Tables in this domain:** `Campaign`, `CampaignOffer`, `Course`, `Enrollment`, `Certificate`.

**Referenced from other domains:** `Branch`, `Employee`, `Product`.

Column details: [data dictionary](../data_dictionary.md) · [Back to index](README.md)
