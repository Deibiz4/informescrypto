# PowerShell script to run the daily report using the project's venv
# Usage: run this script from project root (or schedule it via Task Scheduler).

$venvPython = Join-Path -Path $PSScriptRoot -ChildPath ".\.venv\Scripts\python.exe"
if (-Not (Test-Path $venvPython)) {
    Write-Error "Virtualenv python not found at $venvPython. Activate your venv or adjust the path."
    exit 1
}

# Run report_builder.py and capture output
$timestamp = Get-Date -Format "yyyyMMdd_HHmm"
$log = Join-Path -Path $PSScriptRoot -ChildPath "reports\run_$timestamp.log"
Write-Output "Running daily report..." | Tee-Object -FilePath $log -Append
& $venvPython (Join-Path $PSScriptRoot 'report_builder.py') 2>&1 | Tee-Object -FilePath $log -Append
Write-Output "Report run finished. See log: $log" | Tee-Object -FilePath $log -Append
