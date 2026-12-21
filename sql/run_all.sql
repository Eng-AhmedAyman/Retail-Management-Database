/* ============================================================
   Build the core RetailDB (fundamentals): database, tables, keys,
   CHECK constraints and sample data.

   SSMS:  1) enable  Query > SQLCMD Mode
          2) change SqlFolder below to the full path of THIS sql folder
          3) execute
   Without SQLCMD mode use run_all.ps1, or run the five files below in order.
   Then open 04_queries\001_verify_load.sql.
   ============================================================ */
:setvar SqlFolder "C:\path\to\retail-management-database\sql"

:on error exit
:r "$(SqlFolder)\01_schema\001_create_database.sql"
:r "$(SqlFolder)\01_schema\002_create_tables.sql"
:r "$(SqlFolder)\02_constraints\001_foreign_keys.sql"
:r "$(SqlFolder)\02_constraints\002_check_constraints.sql"
:r "$(SqlFolder)\03_seed_data\001_seed_data.sql"
