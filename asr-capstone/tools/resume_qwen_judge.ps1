# Starts run_qwen_judge.ps1 in a new window, unless it is already running.
# Made for a scheduled restart after a pause: if the loop was started again by hand
# in the meantime, this does nothing, so two copies never write the same answers file.
#
#   .\resume_qwen_judge.ps1

$running = Get-CimInstance Win32_Process |
    Where-Object { $_.CommandLine -match 'run_qwen_judge\.ps1|judge_failures\.py' }
if ($running) {
    Write-Host "The Qwen judge is already running (process $($running[0].ProcessId)); nothing to do."
    exit 0
}
$script = Join-Path $PSScriptRoot "run_qwen_judge.ps1"
Start-Process powershell.exe -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-File", "`"$script`""
