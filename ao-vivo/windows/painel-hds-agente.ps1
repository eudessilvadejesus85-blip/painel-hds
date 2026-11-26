# Painel dos HDs — agente do Windows. Lê os discos ligados e manda para o painel.
# Só LÊ espaço e nome dos discos. Não abre, não move e não apaga nada.
$ErrorActionPreference = 'SilentlyContinue'
$conf  = Join-Path $env:USERPROFILE '.painel-hds'
$token = (Get-Content (Join-Path $conf 'token') -Raw).Trim()
if (-not $token) { exit }
$url = 'https://painel-hds.eudessilvadejesus85.workers.dev/atualizar'
$hds = @(Get-Volume | Where-Object { $_.DriveLetter -and $_.Size -gt 0 } | ForEach-Object {
  $nome = if ($_.FileSystemLabel) { "$($_.FileSystemLabel) ($($_.DriveLetter):)" } else { "Disco $($_.DriveLetter):" }
  [ordered]@{ nome = $nome; totalKB = [int64]($_.Size / 1KB); usadoKB = [int64](($_.Size - $_.SizeRemaining) / 1KB);
              livreKB = [int64]($_.SizeRemaining / 1KB); fs = "$($_.FileSystem)"; interno = ($_.DriveLetter -eq 'C') }
})
$copias = @(Get-Process robocopy, xcopy).Count
$corpo = [ordered]@{ maquina = $env:COMPUTERNAME; sistema = 'Windows'; copias = $copias; hds = $hds } | ConvertTo-Json -Depth 4 -Compress
Invoke-RestMethod -Uri $url -Method Post -Headers @{ Authorization = "Bearer $token" } `
  -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($corpo)) -TimeoutSec 15 | Out-Null
