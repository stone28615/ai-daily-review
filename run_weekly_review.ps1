$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $repoRoot

if ($env:AI_DAILY_REVIEW_PYTHON) {
    $pythonExe = $env:AI_DAILY_REVIEW_PYTHON
} elseif (Test-Path (Join-Path $repoRoot ".venv\Scripts\python.exe")) {
    $pythonExe = Join-Path $repoRoot ".venv\Scripts\python.exe"
} else {
    $pythonExe = "python"
}

if ($pythonExe -ne "python" -and -not (Test-Path $pythonExe)) {
    throw "Python executable not found: $pythonExe"
}

$today = (Get-Date).Date
$thisSunday = $today.AddDays(-[int]$today.DayOfWeek)
$weekStart = $thisSunday.AddDays(-7)
$weekEnd = $thisSunday.AddDays(-1)

$startText = $weekStart.ToString("yyyy-MM-dd")
$endText = $weekEnd.ToString("yyyy-MM-dd")

& $pythonExe daily_review.py weekly --start $startText --end $endText
