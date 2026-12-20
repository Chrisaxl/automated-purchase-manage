param([switch]$Aplicar)
$ErrorActionPreference='Stop'
$python=(Get-Command python.exe).Source
Push-Location $PSScriptRoot
try {
    $json=& $python -B -c "from configuracao import cfg, json; print(json.dumps(cfg))"
    if($LASTEXITCODE){throw 'Configuração inválida'}
    $cfg=$json | ConvertFrom-Json
    $zone=(Get-TimeZone).Id
    $iana=''
    if(-not [TimeZoneInfo]::TryConvertWindowsIdToIanaId($zone,[ref]$iana) -or $iana -ne $cfg.fuso){throw "Confira o fuso do Windows e da configuração ($iana)"}
    $settings=New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 3) -RestartCount 2 -RestartInterval (New-TimeSpan -Minutes 10) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
    $days=@{segunda='Monday';terca='Tuesday';quarta='Wednesday';quinta='Thursday';sexta='Friday';sabado='Saturday';domingo='Sunday'}
    foreach($d in $cfg.agenda.PSObject.Properties.Name){
        $mode=if($d -eq $cfg.dia_relatorio){'relatorio'}else{'manual'}
        $action=New-ScheduledTaskAction -Execute $python -Argument ('"'+$PSScriptRoot+'\gestor.py" '+$mode) -WorkingDirectory $PSScriptRoot
        $trigger=New-ScheduledTaskTrigger -Weekly -DaysOfWeek $days[$d] -At $cfg.agenda.$d
        $name="APM-Pedidos-$d"
        "$name $($cfg.agenda.$d) $mode"
        if($Aplicar){
            $prior=Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
            if($prior -and $prior.Actions.WorkingDirectory -ne $PSScriptRoot){throw 'Tarefa de outra pasta'}
            Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings -Force
        }
    }
} finally { Pop-Location }
