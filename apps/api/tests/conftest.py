"""Ortak test altyapısı: her test kendi geçici veritabanı ve sahte anahtarlarıyla çalışır.

Çalıştırma (depo kökü veya apps/api): `python -m pytest apps/api/tests` / `python -m pytest tests`

Korumalar (süreç boyunca açık):
- Geliştiricinin .env dosyası okunmaz, kök data/ klasörüne dokunulmaz.
- İnternete ve yerel Ollama'ya bağlanılmaz.
İhlal, uygulama hatayı yutsa bile testi düşürür. Alt süreçler bu kancanın dışındadır;
onlar `alt_surec` ile uygulamanın geçici kopyasında çalıştırılır.
"""

import base64
import os
import secrets
import shutil
import sqlite3
import subprocess
import sys
from collections.abc import Callable, Iterator
from ipaddress import ip_address
from itertools import count
from pathlib import Path

import pytest

API = Path(__file__).resolve().parents[1]
KOK = API.parents[1]
if str(API) not in sys.path:
    sys.path.insert(0, str(API))

ihlaller: list[str] = []

_ENV = os.path.normcase(KOK / ".env")
_VERI = os.path.normcase(KOK / "data")


def _yasak_yol(yol: object) -> bool:
    if isinstance(yol, bytes):
        yol = os.fsdecode(yol)
    if not isinstance(yol, (str, os.PathLike)):
        return False
    tam = os.path.normcase(os.path.abspath(yol))
    return tam == _ENV or tam == _VERI or tam.startswith(_VERI + os.sep)


def _yasak_adres(host: object, kapi: object) -> bool:
    if isinstance(host, bytes):
        host = host.decode(errors="replace")
    if host in (None, "", "localhost"):
        yerel = True
    else:
        try:
            yerel = ip_address(str(host)).is_loopback
        except ValueError:
            yerel = False
    return not yerel or kapi == 11434


def _bekci(olay: str, bilgi: tuple) -> None:
    ihlal = None
    if olay in ("open", "os.mkdir", "sqlite3.connect"):
        if _yasak_yol(bilgi[0]):
            ihlal = f"{olay}: geliştiricinin dosyası ({bilgi[0]})"
    elif olay == "socket.connect":
        adres = bilgi[1]
        if isinstance(adres, tuple) and _yasak_adres(adres[0], adres[1]):
            ihlal = f"{olay}: {adres}"
    elif olay == "socket.getaddrinfo" and _yasak_adres(bilgi[0], bilgi[1]):
        ihlal = f"{olay}: {bilgi[0]}"
    if ihlal:
        ihlaller.append(ihlal)
        raise RuntimeError(f"Test yalıtımı ihlali: {ihlal}")


sys.addaudithook(_bekci)

from app import config, db  # noqa: E402  (önce sys.path ve bekçi hazırlanır)


def _anahtar() -> str:
    return base64.b64encode(secrets.token_bytes(32)).decode()


# Her çalıştırmada yeniden üretilir; depoda anahtar durmaz.
ANAHTARLAR = {
    "JWT_SECRET": secrets.token_urlsafe(48),
    "ALAN_SIFRELEME_ANAHTARI": _anahtar(),
    "KASA_ANA_ANAHTAR": _anahtar(),
}


def _ortam_kur(mp: pytest.MonkeyPatch, klasor: Path) -> None:
    """Bütün ayarları ortamdan temizler, yalnızca test değerlerini koyar."""
    for ad in config.Ayarlar.model_fields:
        mp.delenv(ad.upper(), raising=False)
    mp.setitem(config.Ayarlar.model_config, "env_file", None)
    for ad, deger in {
        **ANAHTARLAR,
        "DATABASE_URL": f"sqlite:///{(klasor / 'kopru.db').as_posix()}",
        "SES_DIZINI": str(klasor / "ses"),
        "MODEL_DIZINI": str(klasor / "modeller"),
        "DEMO_MODE": "true",
        "PYTHONIOENCODING": "utf-8",
    }.items():
        mp.setenv(ad, deger)


def _deneme_sayaclarini_sifirla() -> None:
    from app.services import auth

    auth._denemeler.storage.reset()


def _sifirla() -> None:
    if db.motor.cache_info().currsize:
        db.motor().dispose()
    db.motor.cache_clear()
    config.ayarlar.cache_clear()


@pytest.fixture(autouse=True)
def ortam(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[pytest.MonkeyPatch]:
    """Her testte kendiliğinden çalışır. Ayar değiştirmek için `ayar_degistir` kullanın."""
    ihlaller.clear()
    _sifirla()
    _ortam_kur(monkeypatch, tmp_path)
    # Bazı kütüphaneler çalışma klasöründeki .env dosyasını kendiliğinden okur (ör. pydantic-settings
    # varsayılanı, python-dotenv kullananlar); geçici klasörde böyle dosya yoktur.
    monkeypatch.chdir(tmp_path)
    _deneme_sayaclarini_sifirla()  # giriş sınırı sayaçları süreç belleğindedir; testler birbirini etkilemesin
    yield monkeypatch
    _sifirla()
    assert not ihlaller, f"Test yalıtımı ihlali: {ihlaller}"


@pytest.fixture
def anahtarlar() -> dict[str, str]:
    return dict(ANAHTARLAR)


@pytest.fixture
def ayar_degistir(ortam: pytest.MonkeyPatch) -> Callable[..., None]:
    """`ayar_degistir(DEMO_MODE="false", HF_TOKEN=None)`; None değişkeni kaldırır."""

    def degistir(**degerler: str | None) -> None:
        for ad, deger in degerler.items():
            if deger is None:
                ortam.delenv(ad, raising=False)
            else:
                ortam.setenv(ad, deger)
        _sifirla()

    return degistir


@pytest.fixture
def vt_yolu(tmp_path: Path) -> Path:
    return tmp_path / "kopru.db"


@pytest.fixture
def veritabani(ortam: pytest.MonkeyPatch, vt_yolu: Path) -> Path:
    """Tabloları oluşturulmuş boş veritabanının yolu."""
    db.tablolari_olustur()
    return vt_yolu


@pytest.fixture
def ham(veritabani: Path) -> Iterator[sqlite3.Connection]:
    """Uygulamayı atlayan bağlantı (kurcalama ve dosya denetimi). Yabancı anahtar denetimi kapalıdır."""
    baglanti = sqlite3.connect(veritabani, isolation_level=None)
    yield baglanti
    baglanti.close()


@pytest.fixture(scope="session")
def _tohum_sablonu(tmp_path_factory: pytest.TempPathFactory) -> Path:
    from app.seed import seed_yukle

    klasor = tmp_path_factory.mktemp("tohum")
    with pytest.MonkeyPatch.context() as mp:
        _sifirla()
        _ortam_kur(mp, klasor)
        seed_yukle()
        _sifirla()  # son bağlantı kapanınca WAL ana dosyaya yazılır
    return klasor / "kopru.db"


@pytest.fixture
def demo_verisi(_tohum_sablonu: Path, ortam: pytest.MonkeyPatch, vt_yolu: Path) -> Path:
    """Demo verisi yüklü veritabanı; seed oturumda bir kez çalışır, her test kendi kopyasını alır."""
    shutil.copyfile(_tohum_sablonu, vt_yolu)
    return vt_yolu


@pytest.fixture
def uygulama(ortam: pytest.MonkeyPatch):
    from app.main import uygulama_olustur

    return uygulama_olustur()


@pytest.fixture
def istemci(uygulama) -> Iterator:
    """Demo verisi gerekiyorsa testte `demo_verisi` fikstürünü `istemci`den önce isteyin."""
    from fastapi.testclient import TestClient

    with TestClient(uygulama) as baglanti:
        yield baglanti


@pytest.fixture
def kisi(veritabani: Path) -> Callable[[str], int]:
    """Kullanıcı ekler, numarasını döndürür; öğrencide `ogrenci` satırının numarası döner."""
    from sqlmodel import Session

    from app.models import Kullanici, Ogrenci, Rol, YasGrubu

    sira = count(1)

    def ekle(rol: str) -> int:
        n = next(sira)
        with Session(db.motor()) as oturum:
            satir = kullanici = Kullanici(
                kullanici_adi=f"deneme{n}", parola_ozeti="x", rol=Rol(rol), gorunen_ad_sifreli=b"x"
            )
            oturum.add(kullanici)
            oturum.flush()
            if rol == "ogrenci":
                satir = Ogrenci(
                    kullanici_id=kullanici.id, takma_ad=f"DENEME-{n}", yas_grubu=YasGrubu.LISE, sinif="9-A"
                )
                oturum.add(satir)
            oturum.commit()
            return satir.id

    return ekle


def uygulamayi_kopyala(kok: Path) -> Path:
    api = kok / "apps" / "api"
    shutil.copytree(API / "app", api / "app", ignore=shutil.ignore_patterns("__pycache__"))
    return api


@pytest.fixture(scope="session")
def api_kopyasi(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Uygulamanın geçici kopyası: alt süreçte depo kökü geçici klasör olur, gerçek .env görülmez."""
    return uygulamayi_kopyala(tmp_path_factory.mktemp("kok"))


@pytest.fixture
def alt_surec(api_kopyasi: Path, ortam: pytest.MonkeyPatch) -> Iterator[Callable[..., subprocess.Popen]]:
    """`alt_surec("-m", "app.seed", "--demo")` → Popen. Test biterken açık kalan süreç kapatılır."""
    surecler: list[subprocess.Popen] = []

    def baslat(*arguman: str, **secenekler) -> subprocess.Popen:
        surec = subprocess.Popen(
            [sys.executable, *arguman],
            cwd=api_kopyasi,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            **secenekler,
        )
        surecler.append(surec)
        return surec

    yield baslat
    for surec in surecler:
        if surec.poll() is None:
            surec.kill()
            surec.communicate()
