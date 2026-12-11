Import-Csv experiment_bootstrap\1180.review_receipts.tsv | Group-Object "4b_valid","8b_valid" | ForEach-Object { Write-Output "Group: $($_.Group[0].4b_valid),$($_.Group[0].8b_valid) - Count: $($_.Count)" } | Out-String | Write-Output
$csv = Import-Csv experiment_bootstrap\1180.review_receipts.tsv
$csv | Where-Object { $_."Double Reviewed" -eq 0 -and $_."Single Reviewed" -eq 0 -and $_."No Review" -eq 0 -and Test-Path $_."Path" } | Select-Object -First 1 | Format-Custom -Property "Path","4b_valid","8b_valid" | Out-String | Write-Output
