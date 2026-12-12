# Qwen 3.8 reads the cases of a judge sample it has no answer for yet, 500 at a time.
# Each batch takes the lowest case ids with no answer. The samples are shuffled, so
# stopping at any point leaves a fair random draw of what was left.
# To stop: close this window. Answers are saved one by one, so only the case in
# progress is lost, and running this script again carries on where it stopped.
#
#   .\run_qwen_judge.ps1                                         # full-v1 (the original line-up)
#   .\run_qwen_judge.ps1 -Sample nemotron-v1 -Extra nemotron     # Nemotron's cases (LINEUP_EXTRA)

param(
    [string]$Sample = "full-v1",
    [string]$Extra = "",
    # Only the cases in findings/judge/<name>.csv. 19 Nov 2026 (Noah): qwen-targets-v1 first,
    # every case Sonnet called changed or opposite and a random 10% of the rest.
    [string]$Subset = ""
)

$repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
Set-Location $repo
$Host.UI.RawUI.WindowTitle = "Qwen judge ($Sample)"
$env:PYTHONIOENCODING = "utf-8"
$env:LINEUP_EXTRA = $Extra

$python = ".\.venv\Scripts\python.exe"
$judgeDir = if ($Extra) { "asr-capstone\findings\with-$Extra\judge" } else { "asr-capstone\findings\judge" }
$answers = Join-Path $judgeDir "answers-qwen3.8-27b-$Sample.csv"
$logDir = "D:\scotus-corpus\experiments\judge"
$log = Join-Path $logDir "qwen-$Sample.log"
$only = if ($Subset) { "--subset $Subset" } else { "" }
New-Item -ItemType Directory -Force $logDir | Out-Null

while ($true) {
    $before = if (Test-Path $answers) { (Get-Item $answers).Length } else { 0 }
    Write-Host "$(Get-Date -Format 'MM-dd HH:mm') starting a batch of 500. Progress is in $log"
    cmd /c "$python asr-capstone\tools\judge_failures.py --prompt 0.4 --model qwen3.8:27b --think --sample $Sample --ask meaning --sizes minute --max-new 500 $only >> `"$log`" 2>&1"
    $code = $LASTEXITCODE
    $after = if (Test-Path $answers) { (Get-Item $answers).Length } else { 0 }

    # No new answers means every case is read, or the batch failed. Either way, stop.
    if ($code -ne 0 -or $after -eq $before) {
        Write-Host "$(Get-Date -Format 'MM-dd HH:mm') stopped: exit code $code, answers file grew by $($after - $before) bytes."
        Add-Content $log "$(Get-Date -Format 'MM-dd HH:mm') loop stopped: exit code $code, answers file grew by $($after - $before) bytes."
        break
    }
}
