$task = Get-ScheduledTask -TaskName 'AI Weekly Review' -ErrorAction SilentlyContinue
if ($task) {
    Unregister-ScheduledTask -TaskName 'AI Weekly Review' -Confirm:$false
}
