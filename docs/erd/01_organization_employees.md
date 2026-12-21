# 1. Organization & Employees

Branches, departments, employees, their employment type (full-time, part-time, contract), roles (sales rep, tech support) and dependents.

```mermaid
erDiagram
    Branch {
        int BranchID PK
        varchar BranchCode UK
        nvarchar Name
        nvarchar Address
        date OpeningDate
    }
    BranchPhone {
        int BranchID PK, FK
        varchar PhoneNumber PK
    }
    Department {
        int BranchID PK, FK
        int DeptNumber PK
        nvarchar Name
        int ManagerEmpID FK
    }
    Employee {
        int EmpID PK
        varchar NationalID UK
        nvarchar FirstName
        nvarchar LastName
        date BirthDate
        nvarchar Gender
        date HireDate
        nvarchar Address
        int BranchID FK
        int DeptNumber FK
        int SupervisorEmpID FK
        char EmploymentType
    }
    EmployeePhone {
        int EmpID PK, FK
        varchar PhoneNumber PK
    }
    Dependent {
        int EmpID PK, FK
        nvarchar DependentName PK
        date BirthDate
        nvarchar Gender
        nvarchar Relationship
    }
    FullTimeEmployee {
        int EmpID PK, FK
        char EmploymentType FK
        decimal Salary
        decimal Allowance
        int LeaveBalance
    }
    PartTimeEmployee {
        int EmpID PK, FK
        char EmploymentType FK
        decimal HourlyRate
        decimal WeeklyHours
    }
    ContractEmployee {
        int EmpID PK, FK
        char EmploymentType FK
        date StartDate
        date EndDate
        decimal ContractValue
    }
    SalesRep {
        int EmpID PK, FK
        decimal Commission
    }
    TechSupport {
        int EmpID PK, FK
        nvarchar Specialization
    }
    Branch ||--o{ BranchPhone : "BranchID"
    Branch ||--o{ Department : "BranchID"
    Employee |o--o{ Department : "ManagerEmpID"
    Department ||--o{ Employee : "BranchID+DeptNumber"
    Employee |o--o{ Employee : "SupervisorEmpID"
    Employee ||--o{ EmployeePhone : "EmpID"
    Employee ||--o{ Dependent : "EmpID"
    Employee ||--o| FullTimeEmployee : "EmpID+EmploymentType"
    Employee ||--o| PartTimeEmployee : "EmpID+EmploymentType"
    Employee ||--o| ContractEmployee : "EmpID+EmploymentType"
    Employee ||--o| SalesRep : "EmpID"
    Employee ||--o| TechSupport : "EmpID"
```

**Tables in this domain:** `Branch`, `BranchPhone`, `Department`, `Employee`, `EmployeePhone`, `Dependent`, `FullTimeEmployee`, `PartTimeEmployee`, `ContractEmployee`, `SalesRep`, `TechSupport`.

Column details: [data dictionary](../data_dictionary.md) · [Back to index](README.md)
