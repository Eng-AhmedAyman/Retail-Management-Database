/* ============================================================
   Retail Management Database  -  Step 1: create the database
   Target: Microsoft SQL Server 2019 or later
   ============================================================ */
USE master;
GO

IF DB_ID(N'RetailDB') IS NOT NULL
BEGIN
    ALTER DATABASE RetailDB SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE RetailDB;
END
GO

CREATE DATABASE RetailDB;
GO

ALTER DATABASE RetailDB SET RECOVERY SIMPLE;
GO
