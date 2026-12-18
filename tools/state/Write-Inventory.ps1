# Run from the existing infra/terraform directory in Windows PowerShell.
$ErrorActionPreference = 'Stop'
$inventoryLines = & tofu output -raw ansible_inventory
if ($LASTEXITCODE -ne 0) { throw 'tofu output failed; inventory was not overwritten.' }
$inventoryText = ($inventoryLines -join "`n") + "`n"
$inventoryPath = [IO.Path]::GetFullPath((Join-Path (Get-Location).Path '../ansible/inventory.ini'))
[IO.File]::WriteAllText($inventoryPath, $inventoryText, [Text.UTF8Encoding]::new($false))
Write-Host "Inventory saved as UTF-8 without BOM: $inventoryPath"
