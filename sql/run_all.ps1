<#
  Builds the core RetailDB with sqlcmd (tables, constraints, sample data).
  Usage:  .\run_all.ps1                         # local default instance, Windows authentication
          .\run_all.ps1 -Server ".\SQLEXPRESS"
  Requires the sqlcmd utility (installed with SQL Server tools).
#>
param([string]$Server = "localhost")

$files = @(
  "01_schema\001_create_database.sql", "01_schema\002_create_tables.sql",
  "02_constraints\001_foreign_keys.sql", "02_constraints\002_check_constraints.sql",
  "03_seed_data\001_seed_data.sql"
)
Set-Location $PSScriptRoot
foreach ($f in $files) {
  Write-Host "==> $f" -ForegroundColor Cyan
  sqlcmd -S $Server -E -b -I -i $f
  if ($LASTEXITCODE -ne 0) { Write-Host "Failed: $f" -ForegroundColor Red; exit 1 }
}
Write-Host "RetailDB core built. Next: open sql\04_queries\001_verify_load.sql" -ForegroundColor Green
