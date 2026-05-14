$task = Get-ScheduledTask -TaskName 'AI Daily Review' -ErrorAction SilentlyContinue
if ($task) {
    Unregister-ScheduledTask -TaskName 'AI Daily Review' -Confirm:$false
}