Write-Host "=== csv-ai-mapper CLI examples ===" -ForegroundColor Cyan

$ROOT = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ROOT

# 1) Generic example
Write-Host "`n[1/6] Generic example - Schema Mode" -ForegroundColor Yellow
python -m csv_ai_mapper schema-map `
  --input examples/sample.csv `
  --schema schemas/example_schema.yaml `
  --output-csv examples/sample_mapped.csv `
  --report-json examples/sample_report_schema_mode.json `
  --context-file contexts/context.txt

Write-Host "`n[2/6] Generic example - Discovery Mode" -ForegroundColor Yellow
python -m csv_ai_mapper schema-map `
  --input examples/sample.csv `
  --output-csv examples/sample_repaired.csv `
  --report-json examples/sample_report_discovery_mode.json `
  --context-file contexts/context.txt

# 2) HR employees
Write-Host "`n[3/6] HR employees - Schema Mode" -ForegroundColor Yellow
python -m csv_ai_mapper schema-map `
  --input examples/hr_employees.csv `
  --schema schemas/hr_employees.yaml `
  --output-csv examples/hr_employees_mapped.csv `
  --report-json examples/hr_employees_report.json `
  --context-file contexts/context_hr.txt

Write-Host "`n[4/6] HR employees - Discovery Mode" -ForegroundColor Yellow
python -m csv_ai_mapper schema-map `
  --input examples/hr_employees.csv `
  --output-csv examples/hr_employees_repaired.csv `
  --report-json examples/hr_employees_discovery.json `
  --context-file contexts/context_hr.txt

# 3) Logistics orders
Write-Host "`n[5/6] Logistics orders - Schema Mode" -ForegroundColor Yellow
python -m csv_ai_mapper schema-map `
  --input examples/logistics_orders.csv `
  --schema schemas/logistics_orders.yaml `
  --output-csv examples/logistics_orders_mapped.csv `
  --report-json examples/logistics_orders_report.json `
  --context-file contexts/context_logistics.txt

Write-Host "`n[6/6] Logistics orders - Discovery Mode" -ForegroundColor Yellow
python -m csv_ai_mapper schema-map `
  --input examples/logistics_orders.csv `
  --output-csv examples/logistics_orders_repaired.csv `
  --report-json examples/logistics_orders_discovery.json `
  --context-file contexts/context_logistics.txt

Write-Host "`nAll CLI examples completed." -ForegroundColor Green
