$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$scriptPath = Join-Path $repoRoot "run_weekly_review.ps1"

if (-not (Test-Path $scriptPath)) {
    throw "Weekly runner not found: $scriptPath"
}

$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$scriptPath`""
$trigger = New-ScheduledTaskTrigger -Weekly -WeeksInterval 1 -DaysOfWeek Sunday -At "09:00"
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

Register-ScheduledTask `
    -TaskName "AI Weekly Review" `
    -Action $action `
    -Trigger $trigger `
    -Settings $settings `
    -Description "Run ai-daily-review weekly every Sunday at 09:00 for previous Sunday to Saturday" `
    -Force
