"""Testler geliştiricinin .env dosyasından, kök data/ klasöründen ve ağdan bağımsızdır."""

import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

import pytest
from conftest import KOK, ihlaller, uygulamayi_kopyala

from app import config
from app.config import Ayarlar, ayarlar
from app.db import motor

TESTLER = Path(__file__).parent


def test_ayarlar_gecici_klasoru_gosterir(tmp_path):
    ayar = ayarlar()
    assert Path(motor().url.database).is_relative_to(tmp_path)
    assert ayar.ses_dizini.is_relative_to(tmp_path)
    assert ayar.model_dizini.is_relative_to(tmp_path)
    assert ayar.demo_mode is True
    assert config.KOK == KOK


def test_ortamda_gercek_anahtar_kalmaz():
    assert ayarlar().anthropic_api_key is None
    assert ayarlar().hf_token is None
    assert Ayarlar.model_config["env_file"] is None


@pytest.mark.parametrize("ad", [".env", "data/kopru.db", "data/ses/x.enc"])
def test_bekci_gelistirici_dosyasini_acmaz(ad):
    with pytest.raises(RuntimeError, match="yalıtımı ihlali"):
        open(KOK / ad)
    assert len(ihlaller) == 1
    ihlaller.clear()


@pytest.mark.parametrize("adres", [("192.0.2.1", 443), ("127.0.0.1", 11434)])
def test_bekci_aga_cikmaz(adres):
    with socket.socket() as soket, pytest.raises(RuntimeError, match="yalıtımı ihlali"):
        soket.connect(adres)
    assert len(ihlaller) == 1
    ihlaller.clear()


# Okunursa: veritabanı data/ altında açılır, API_HOST ve gerekçe sınırı yüzünden ayarlar reddedilir.
ZEHIRLI_ENV = """\
DATABASE_URL=sqlite:///./data/gelistirici.db
SES_DIZINI=./data/ses
MODEL_DIZINI=./data/modeller
API_HOST=0.0.0.0
KASA_GEREKCE_MIN_KARAKTER=5
HF_TOKEN=gelistirici-anahtari
ANTHROPIC_API_KEY=gelistirici-anahtari
"""


def test_paket_iki_klasorden_de_gercek_dosyalara_dokunmadan_calisir(tmp_path):
    """Depo kopyasında, zehirli .env ile: kökten ve apps/api içinden aynı testler geçer."""
    kok = tmp_path / "depo"
    api = uygulamayi_kopyala(kok)
    shutil.copytree(TESTLER, api / "tests", ignore=shutil.ignore_patterns("__pycache__"))
    env_dosyasi = kok / ".env"
    env_dosyasi.write_text(ZEHIRLI_ENV, encoding="utf-8")
    # Kabukta kalmış geliştirici değerleri de etkilememeli.
    ortam = {**os.environ, "DATABASE_URL": "sqlite:///./data/kabuk.db", "API_HOST": "0.0.0.0", "HF_TOKEN": "kabuk"}

    secim = "ayarlar_gecici_klasoru or gercek_anahtar_kalmaz or saglik_ucu or seed_iki_kez"
    surecler = [
        subprocess.Popen(
            [sys.executable, "-m", "pytest", yol, "-q", "-k", secim, "-p", "no:cacheprovider"]
            + [f"--basetemp={tmp_path / f'gecici{n}'}"],
            cwd=klasor,
            env=ortam,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
        )
        for n, (klasor, yol) in enumerate([(kok, "apps/api/tests"), (api, "tests")])
    ]
    ciktilar = [surec.communicate(timeout=120)[0] for surec in surecler]
    for surec, cikti in zip(surecler, ciktilar, strict=True):
        assert surec.returncode == 0, cikti
        assert "4 passed" in cikti, cikti

    assert not (kok / "data").exists()
    assert env_dosyasi.read_text(encoding="utf-8") == ZEHIRLI_ENV
