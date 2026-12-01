param(
    [string]$Dest = "$env:LOCALAPPDATA\Programs\LCOpticsStudio",
    [string]$Desktop = [Environment]::GetFolderPath('Desktop')
)
$ErrorActionPreference = 'Stop'
try {
    $src = Join-Path $PSScriptRoot 'programma'
    if (-not (Test-Path "$src\LCOpticsStudio.exe")) { throw "Non trovo il programma. Estrai prima TUTTO lo zip, poi riprova." }
    Write-Host "Copio LC Optics Studio, attendi..."
    & "$env:SystemRoot\System32\robocopy.exe" $src $Dest /MIR /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Copia non riuscita. Se LC Optics Studio e' aperto, chiudilo e riprova." }
    $exe = Join-Path $Dest 'LCOpticsStudio.exe'
    $w = New-Object -ComObject WScript.Shell
    $lnk = Join-Path $Desktop 'LC Optics Studio.lnk'
    $k = $w.CreateShortcut($lnk)
    $k.TargetPath = $exe
    $k.WorkingDirectory = $Dest
    $k.IconLocation = "$exe,0"
    $k.Description = 'LC Optics Studio - Lorenzo Fiorentini'
    $k.Save()
    Write-Host "Fatto! Trovi l'icona sul desktop: LC Optics Studio"
    exit 0
} catch {
    Write-Host "ERRORE: $($_.Exception.Message)"
    exit 1
}
