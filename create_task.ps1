$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$batchPath = Join-Path $repoRoot "run_daily_review.bat"

if (-not (Test-Path $batchPath)) {
    throw "Daily runner not found: $batchPath"
}

$action = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c `"$batchPath`""
$trigger = New-ScheduledTaskTrigger -Daily -At "23:30"
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

Register-ScheduledTask `
    -TaskName "AI Daily Review" `
    -Action $action `
    -Trigger $trigger `
    -Settings $settings `
    -Description "Run ai-daily-review daily at 23:30" `
    -Force
