# Keeps Windows from sleeping while a long WSL job runs; changes no power settings.
# Exits when the job's done-marker appears or after -MaxHours, whichever comes first.
#   powershell -WindowStyle Hidden -File keep_awake.ps1 -DoneFile \\wsl$\Ubuntu-24.04\home\<user>\vla\x.done
param(
    [Parameter(Mandatory)][string]$DoneFile,
    [double]$MaxHours = 12
)

Add-Type -Namespace Win32 -Name Power -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);
'@
$ES_CONTINUOUS = [uint32]"0x80000000"
$ES_SYSTEM_REQUIRED = [uint32]"0x00000001"

$deadline = (Get-Date).AddHours($MaxHours)
try {
    while ((Get-Date) -lt $deadline -and -not (Test-Path $DoneFile)) {
        [Win32.Power]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED) | Out-Null
        Start-Sleep -Seconds 60
    }
}
finally {
    [Win32.Power]::SetThreadExecutionState($ES_CONTINUOUS) | Out-Null  # release: normal sleep rules again
}
