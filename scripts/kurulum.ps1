<#
.SYNOPSIS
  KÖPRÜ kurulumu (Windows PowerShell 5.1+). Etkileşimsizdir, yeniden çalıştırılabilir.
.DESCRIPTION
  Her şey depodaki .venv içine kurulur; sistem geneline kurulum yapılmaz.
.PARAMETER YapayZeka
  GPU'lu yapay zekâ bileşenlerini de kurar (PyTorch CUDA 12.8 + requirements-ai.txt) ve CUDA'yı sınar.
.PARAMETER Demo
  Uydurma demo verisini ve demo hesaplarını yükler (app.seed --demo). Verilmezse ve .env içinde
  DEMO_MODE=true değilse seed atlanır.
.PARAMETER EnvAtla
  .env dosyası oluşturma adımını atlar.
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\kurulum.ps1 -YapayZeka -Demo
#>
[CmdletBinding()]
param(
    [switch]$YapayZeka,
    [switch]$Demo,
    [switch]$EnvAtla
)

$ErrorActionPreference = 'Stop'
$TorchDizini = 'https://download.pytorch.org/whl/cu128'

# Konsol yoksa (yönlendirilmiş çıktı) kodlama ayarı başarısız olabilir; kurulumu durdurmaz.
try { [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch { }
$env:PYTHONUTF8 = '1'
$env:PIP_REQUIRE_VIRTUALENV = '1'
$env:PIP_DISABLE_PIP_VERSION_CHECK = '1'
$env:PIP_NO_INPUT = '1'
# "py -3.13" eksik sürümü kendiliğinden kurmasın.
$env:PYTHON_MANAGER_AUTOMATIC_INSTALL = 'false'

$Kok = Split-Path -Parent $PSScriptRoot
$VenvPython = Join-Path $Kok '.venv\Scripts\python.exe'

function Yaz-Adim([string]$Metin) { Write-Host "`n== $Metin" -ForegroundColor Cyan }

function Calistir([string]$Ad, [string]$Komut, [string[]]$Argumanlar) {
    & $Komut @Argumanlar
    if ($LASTEXITCODE -ne 0) { throw "$Ad başarısız oldu (çıkış kodu $LASTEXITCODE)." }
}

# 64 bit Python için "313" gibi bir değer, aksi hâlde boş metin döndürür.
function Surum-Oku([string]$Komut, [string[]]$OnEk) {
    # PowerShell 5.1, yönlendirilen stderr satırını "Stop" altında hataya çevirir.
    $ErrorActionPreference = 'Continue'
    try {
        $cikti = & $Komut @OnEk '-c' 'import sys; print(sys.version_info[0]*100+sys.version_info[1] if sys.maxsize>2**32 else 0)' 2>$null
        if ($LASTEXITCODE -eq 0) { return "$cikti".Trim() }
    } catch { }
    return ''
}

function Python313-Bul {
    $adaylar = @(
        @{ Komut = 'python3.13'; OnEk = @() },
        @{ Komut = 'python';     OnEk = @() },
        @{ Komut = 'py';         OnEk = @('-3.13') }
    )
    foreach ($aday in $adaylar) {
        if (-not (Get-Command $aday.Komut -CommandType Application -ErrorAction SilentlyContinue)) { continue }
        if ((Surum-Oku $aday.Komut $aday.OnEk) -eq '313') { return $aday }
    }
    throw 'Python 3.13 (64 bit) bulunamadı. Başka sürüm (3.14 dahil) kabul edilmez. Python 3.13 kurup betiği yeniden çalıştırın.'
}

function Env-Degeri-Dolu([string]$Dosya, [string]$Ad) {
    return [bool](Select-String -LiteralPath $Dosya -Pattern "^\s*$Ad\s*=\s*[^\s#]" -Quiet)
}

Push-Location -LiteralPath $Kok
try {
    Yaz-Adim 'Python 3.13 sanal ortamı'
    if (Test-Path -LiteralPath $VenvPython) {
        if ((Surum-Oku $VenvPython @()) -ne '313') {
            throw 'Var olan .venv çalışmıyor veya Python 3.13 değil. .venv klasörünü silip betiği yeniden çalıştırın.'
        }
        Write-Host '.venv zaten var (Python 3.13).'
    } else {
        $py = Python313-Bul
        Calistir 'Sanal ortam oluşturma' $py.Komut ($py.OnEk + @('-m', 'venv', (Join-Path $Kok '.venv')))
        if ((Surum-Oku $VenvPython @()) -ne '313') { throw 'Oluşturulan .venv Python 3.13 değil.' }
    }

    Yaz-Adim 'Çekirdek bağımlılıklar (requirements.txt)'
    Calistir 'Çekirdek bağımlılık kurulumu' $VenvPython @('-m', 'pip', 'install', '--progress-bar', 'off', '-r', (Join-Path $Kok 'requirements.txt'))

    if ($YapayZeka) {
        $aiDosyasi = Join-Path $Kok 'requirements-ai.txt'
        # torch sürümünün tek kaynağı requirements-ai.txt; CUDA derlemesi önce kendi dizininden kurulur.
        $torchPaketleri = @(Get-Content -LiteralPath $aiDosyasi -Encoding UTF8 |
            ForEach-Object { if ($_ -match '^(torch|torchaudio)==[^\s#]+') { $Matches[0] } })
        if ($torchPaketleri.Count -ne 2) { throw 'requirements-ai.txt içinde torch ve torchaudio sürümleri bulunamadı.' }

        Yaz-Adim "PyTorch CUDA 12.8 ($($torchPaketleri -join ', ')); yaklaşık 3 GB indirme"
        Calistir 'PyTorch kurulumu' $VenvPython (@('-m', 'pip', 'install', '--progress-bar', 'off') + $torchPaketleri + @('--index-url', $TorchDizini))

        Yaz-Adim 'Yapay zekâ bağımlılıkları (requirements-ai.txt)'
        Calistir 'Yapay zekâ bağımlılık kurulumu' $VenvPython @('-m', 'pip', 'install', '--progress-bar', 'off', '-r', $aiDosyasi)
    }

    Calistir 'Bağımlılık tutarlılık denetimi (pip check)' $VenvPython @('-m', 'pip', 'check')

    if ($YapayZeka) {
        Yaz-Adim 'CUDA duman testi'
        # Çift tırnak kullanma: PowerShell 5.1 yerel komuta geçirirken siler.
        $duman = @'
import torch
assert torch.cuda.is_available(), 'torch CUDA kullanamiyor'
x = torch.randn(512, 512)
assert torch.allclose((x.cuda() @ x.cuda()).cpu(), x @ x, atol=1e-2), 'GPU ve CPU sonucu farkli'
import ctranslate2
assert ctranslate2.get_cuda_device_count() > 0, 'ctranslate2 GPU gormuyor'
print('CUDA duman testi gecti:', torch.__version__, torch.cuda.get_device_name(0))
'@
        Calistir 'CUDA duman testi (GPU olmadan demo modu yine çalışır)' $VenvPython @('-c', $duman)
    }

    Yaz-Adim 'Ortam dosyası (.env)'
    $envDosyasi = Join-Path $Kok '.env'
    if (Test-Path -LiteralPath $envDosyasi) {
        Write-Host '.env zaten var; değiştirilmedi.'
    } elseif ($EnvAtla) {
        Write-Host '.env oluşturma atlandı (-EnvAtla).'
    } else {
        Copy-Item -LiteralPath (Join-Path $Kok '.env.example') -Destination $envDosyasi
        Write-Host '.env, .env.example dosyasından oluşturuldu. Anahtarlar BOŞ; aşağıdaki komutlarla üretip .env içine kendiniz yazın:' -ForegroundColor Yellow
        Write-Host '  JWT_SECRET için:'
        Write-Host '    .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"'
        Write-Host '  ALAN_SIFRELEME_ANAHTARI ve KASA_ANA_ANAHTAR için (her biri için AYRI çalıştırın):'
        Write-Host '    .\.venv\Scripts\python.exe -c "import secrets,base64;print(base64.b64encode(secrets.token_bytes(32)).decode())"'
        Write-Host '  KASA_ANA_ANAHTAR kaybolursa şifreli ses ve kimlik verileri geri getirilemez.'
    }

    Yaz-Adim 'Web bağımlılıkları (apps/web)'
    $web = Join-Path $Kok 'apps\web'
    if (Test-Path -LiteralPath (Join-Path $web 'package.json')) {
        # Node yeni kurulduysa açık terminalin PATH'inde henüz görünmez; varsayılan kurulum yoluna da bakılır.
        $nodeDizini = Join-Path $env:ProgramFiles 'nodejs'
        if (-not (Get-Command 'npm.cmd' -ErrorAction SilentlyContinue) -and (Test-Path -LiteralPath (Join-Path $nodeDizini 'npm.cmd'))) {
            $env:PATH = "$nodeDizini;$env:PATH"
        }
        if (-not (Get-Command 'npm.cmd' -ErrorAction SilentlyContinue)) { throw 'npm bulunamadı. Node.js LTS kurup betiği yeniden çalıştırın.' }
        $npmKomutu = if (Test-Path -LiteralPath (Join-Path $web 'package-lock.json')) { 'ci' } else { 'install' }
        Push-Location -LiteralPath $web
        try { Calistir "npm $npmKomutu" 'npm.cmd' @($npmKomutu, '--no-fund', '--no-audit') } finally { Pop-Location }
    } else {
        Write-Host 'apps/web/package.json henüz yok; geçildi.'
    }

    Yaz-Adim 'Veritabanı ve örnek veriler (seed)'
    $api = Join-Path $Kok 'apps\api'
    if (-not (Test-Path -LiteralPath (Join-Path $api 'app\seed.py'))) {
        Write-Host 'apps/api/app/seed.py henüz yok; geçildi.'
    } elseif (-not (Test-Path -LiteralPath $envDosyasi)) {
        Write-Host '.env yok; seed çalıştırılmadı.' -ForegroundColor Yellow
    } else {
        $eksik = @('JWT_SECRET', 'ALAN_SIFRELEME_ANAHTARI', 'KASA_ANA_ANAHTAR' | Where-Object { -not (Env-Degeri-Dolu $envDosyasi $_) })
        if ($eksik.Count -gt 0) {
            Write-Host ".env içinde boş anahtar var ($($eksik -join ', ')); seed çalıştırılmadı. Doldurup betiği yeniden çalıştırın." -ForegroundColor Yellow
        } elseif (-not $Demo -and -not (Select-String -LiteralPath $envDosyasi -Pattern '^\s*DEMO_MODE\s*=\s*true' -Quiet)) {
            Write-Host 'Demo verisi yüklenmedi (parolaları herkesçe bilinen hesaplar açar). İstiyorsanız betiği -Demo ile çalıştırın.' -ForegroundColor Yellow
        } else {
            Push-Location -LiteralPath $api
            try { Calistir 'Seed' $VenvPython @('-m', 'app.seed', '--demo') } finally { Pop-Location }
        }
    }

    Write-Host "`nKurulum tamamlandı." -ForegroundColor Green
} catch {
    Write-Host "`nHATA: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
} finally {
    Pop-Location
}
exit 0
