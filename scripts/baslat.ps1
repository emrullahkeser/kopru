<#
.SYNOPSIS
  KÖPRÜ demosunu tek komutla başlatır: API (127.0.0.1:8000) ve arayüz (http://localhost:3000).
.DESCRIPTION
  .env gerekmez. Şifreleme anahtarları her açılışta bellekte üretilir ve hiçbir dosyaya yazılmaz;
  bu yüzden demo veritabanı da her açılışta sıfırdan kurulur. Kapatmak için Ctrl+C.
.PARAMETER Gercek
  Sesi bu bilgisayardaki modellerle gerçekten işler (NVIDIA GPU ve data\modeller gerekir).
  Verilmezse demo modu çalışır: GPU ve internet gerekmez, sonuçlar sentetiktir.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\baslat.ps1
#>
[CmdletBinding()]
param([switch]$Gercek)

$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch { }

$Kok = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $Kok '.venv\Scripts\python.exe'
$Api = Join-Path $Kok 'apps\api'
$Web = Join-Path $Kok 'apps\web'
$Next = Join-Path $Web 'node_modules\next\dist\bin\next'
$Sesler = Join-Path $Kok 'data\demo-sesler'
$DemoVeri = Join-Path $Kok 'data\demo'

function Yaz-Adim([string]$Metin) { Write-Host "`n== $Metin" -ForegroundColor Cyan }

function Calistir([string]$Ad, [string]$Komut, [string[]]$Argumanlar) {
    & $Komut @Argumanlar
    if ($LASTEXITCODE -ne 0) { throw "$Ad başarısız oldu (çıkış kodu $LASTEXITCODE)." }
}

function Anahtar-Uret {
    $bayt = New-Object byte[] 32
    $uretec = [Security.Cryptography.RandomNumberGenerator]::Create()
    try { $uretec.GetBytes($bayt) } finally { $uretec.Dispose() }
    return [Convert]::ToBase64String($bayt)
}

$apiSureci = $null
try {
    $nodeDizini = Join-Path $env:ProgramFiles 'nodejs'
    if (-not (Get-Command 'node.exe' -ErrorAction SilentlyContinue)) { $env:PATH = "$nodeDizini;$env:PATH" }
    if (-not (Get-Command 'node.exe' -ErrorAction SilentlyContinue)) { throw 'Node.js bulunamadı.' }
    if (-not (Test-Path -LiteralPath $Python) -or -not (Test-Path -LiteralPath $Next)) {
        throw 'Kurulum eksik. Önce: powershell -ExecutionPolicy Bypass -File scripts\kurulum.ps1 -EnvAtla'
    }
    foreach ($kapi in 8000, 3000) {
        if (Get-NetTCPConnection -LocalPort $kapi -State Listen -ErrorAction SilentlyContinue) {
            throw "$kapi numaralı kapı kullanımda. Açık kalan KÖPRÜ penceresini kapatıp yeniden deneyin."
        }
    }

    $env:PYTHONUTF8 = '1'
    $env:JWT_SECRET = Anahtar-Uret
    $env:ALAN_SIFRELEME_ANAHTARI = Anahtar-Uret
    $env:KASA_ANA_ANAHTAR = Anahtar-Uret
    $env:CEREZ_GUVENLI = 'false'
    $env:CORS_ORIGINS = 'http://localhost:3000'
    $env:API_HOST = '127.0.0.1'
    $env:API_PORT = '8000'
    $env:API_IC_URL = 'http://127.0.0.1:8000'
    $env:DATABASE_URL = 'sqlite:///./data/demo/kopru-demo.db'
    $env:DEMO_MODE = if ($Gercek) { 'false' } else { 'true' }
    if ($Gercek) {
        foreach ($ad in 'VAD', 'DIARIZATION', 'STT', 'DUYGU', 'GOMME', 'NER') {
            Set-Item -Path "env:${ad}_ADAPTOR" -Value 'gercek'
        }
    }

    Yaz-Adim 'Demo verisi'
    New-Item -ItemType Directory -Force -Path $DemoVeri | Out-Null
    Get-ChildItem -LiteralPath $DemoVeri -Filter 'kopru-demo.db*' -File | Remove-Item -Force
    Push-Location -LiteralPath $Api
    try { Calistir 'Demo verisi' $Python @('-m', 'app.seed', '--demo') } finally { Pop-Location }
    if (-not (Test-Path -LiteralPath (Join-Path $Sesler 'demo_acil-1_1.wav'))) {
        Calistir 'Demo sesleri' $Python @((Join-Path $Kok 'eval_lab\senaryolar\uret.py'), '--ses', $Sesler)
    }

    Yaz-Adim 'Arayüz derleniyor'
    Push-Location -LiteralPath $Web
    try { Calistir 'Arayüz derlemesi' 'node.exe' @($Next, 'build') } finally { Pop-Location }

    Yaz-Adim $(if ($Gercek) { 'API başlatılıyor, modeller yükleniyor (1-2 dakika sürebilir)' } else { 'API başlatılıyor' })
    $apiSureci = Start-Process -FilePath $Python -ArgumentList '-m', 'app.main' -WorkingDirectory $Api -NoNewWindow -PassThru
    $hazir = $false
    for ($i = 0; $i -lt 480 -and -not $hazir; $i++) {
        if ($apiSureci.HasExited) { throw 'API başlayamadı; nedeni yukarıdaki satırlarda.' }
        try {
            Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8000/sistem/saglik' -TimeoutSec 2 | Out-Null
            $hazir = $true
        } catch { Start-Sleep -Milliseconds 500 }
    }
    if (-not $hazir) { throw 'API 4 dakikada yanıt vermedi.' }

    Write-Host "`nKÖPRÜ hazır: http://localhost:3000" -ForegroundColor Green
    Write-Host '  Rehber: rehber1 / kopru-rehber-demo     Veli: veli1 / kopru-veli-demo     Öğrenci: ogrenci1 / kopru-ogrenci-demo'
    Write-Host "  Demo sesleri: $Sesler"
    Write-Host '  Kapatmak için Ctrl+C'
    Push-Location -LiteralPath $Web
    try { Calistir 'Arayüz' 'node.exe' @($Next, 'start', '--hostname', '127.0.0.1', '--port', '3000') } finally { Pop-Location }
} catch {
    Write-Host "`nHATA: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
} finally {
    if ($apiSureci -and -not $apiSureci.HasExited) { Stop-Process -Id $apiSureci.Id -Force -Confirm:$false }
}
