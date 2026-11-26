# Instala o agente do Painel dos HDs neste Windows (roda a cada 1 minuto, inclusive depois de reiniciar).
# Uso: clique com o botão direito neste arquivo > "Executar com o PowerShell".
$conf = Join-Path $env:USERPROFILE '.painel-hds'
New-Item -ItemType Directory -Force -Path $conf | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'painel-hds-agente.ps1') (Join-Path $conf 'agente.ps1') -Force
$arqToken = Join-Path $conf 'token'
if (-not (Test-Path $arqToken) -or -not (Get-Content $arqToken -Raw)) {
  $s = Read-Host 'Cole o código do agente e aperte Enter' -AsSecureString
  $t = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))
  Set-Content -Path $arqToken -Value $t -NoNewline
}
$acao = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$conf\agente.ps1`""
$gatilho = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 1)
$gatilho2 = New-ScheduledTaskTrigger -AtLogOn
Register-ScheduledTask -TaskName 'Painel dos HDs' -Action $acao -Trigger @($gatilho, $gatilho2) -Force | Out-Null
Start-ScheduledTask -TaskName 'Painel dos HDs'
Write-Host 'Pronto. Este Windows já está mandando os discos para o painel.'
Write-Host "Para desinstalar: Unregister-ScheduledTask -TaskName 'Painel dos HDs'"
