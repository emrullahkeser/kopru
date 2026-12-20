"""Uygulama iskeleti: sağlık ucu, hata yanıtlarında sızıntı, OpenAPI, ağ ayarı."""

import json
import runpy
import sqlite3

import pytest
import uvicorn
from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field
from sqlmodel import Session

from app.db import motor
from app.models import Hedef
from app.yetki import kapi

GIZLI = "GizliDeger-7c1"


class _Girdi(BaseModel):
    parola: str = Field(min_length=200)
    sayi: int = 0


@pytest.fixture
def deneme_istemcisi(uygulama):
    """Gerçek uygulamaya, yalnızca testte bulunan hata uçları eklenir; oturum denetimi burada konu dışıdır."""
    uygulama.dependency_overrides[kapi] = lambda: None

    @uygulama.post("/_deneme/girdi")
    def girdi(veri: _Girdi, adet: int = 0) -> None: ...

    @uygulama.get("/_deneme/hata")
    def hata() -> None:
        raise RuntimeError(f"C:/sunucu/yolu {GIZLI}")

    @uygulama.get("/_deneme/veritabani")
    def veritabani() -> None:
        with Session(motor()) as oturum:
            oturum.add(Hedef(ogrenci_id=999, metin=GIZLI))
            oturum.commit()

    @uygulama.get("/_deneme/409")
    def cakisma() -> None:
        raise HTTPException(409, GIZLI)

    with TestClient(uygulama, raise_server_exceptions=False) as istemci:
        yield istemci


def test_saglik_ucu(istemci):
    yanit = istemci.get("/sistem/saglik")
    assert yanit.status_code == 200
    assert yanit.json() == {"durum": "tamam"}


def test_acilis_tablolari_olusturur(vt_yolu, istemci):
    baglanti = sqlite3.connect(vt_yolu)
    tablolar = {ad for (ad,) in baglanti.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    baglanti.close()
    assert {"kullanici", "ogrenci", "riza", "acil_uyari", "kasa_anahtar", "denetim_log", "is"} <= tablolar


@pytest.mark.parametrize(
    ("istek", "yer"),
    [
        ({"json": {"parola": GIZLI}}, ["body", "parola"]),
        ({"json": {"parola": {"ic": GIZLI}}}, ["body", "parola"]),
        ({"json": {"parola": "x" * 200, "sayi": GIZLI}}, ["body", "sayi"]),
        ({"json": GIZLI}, ["body"]),
        ({"content": f'{{"parola": "{GIZLI}', "headers": {"Content-Type": "application/json"}}, ["body"]),
        ({"json": {"parola": "x" * 200}, "params": {"adet": GIZLI}}, ["query", "adet"]),
    ],
    ids=["kisa", "ic-ice", "sayi", "govde", "bozuk-json", "sorgu"],
)
def test_422_gonderilen_degeri_yansitmaz(deneme_istemcisi, istek, yer):
    yanit = deneme_istemcisi.post("/_deneme/girdi", **istek)
    assert yanit.status_code == 422
    assert GIZLI not in yanit.text
    govde = yanit.json()
    assert govde["kod"] == "gecersiz_istek"
    (alan,) = govde["alanlar"]
    assert set(alan) == {"alan", "tur"}
    assert alan["alan"].split(".")[: len(yer)] == yer


@pytest.mark.parametrize("yol", ["hata", "veritabani"])
def test_500_ic_ayrinti_icermez(deneme_istemcisi, yol):
    yanit = deneme_istemcisi.get(f"/_deneme/{yol}")
    assert yanit.status_code == 500
    assert yanit.json() == {"kod": "sunucu_hatasi", "ileti": "İşlem tamamlanamadı. Yeniden deneyin.", "alanlar": []}


def test_http_hatasinin_ayrintisi_disari_cikmaz(deneme_istemcisi):
    yanit = deneme_istemcisi.get("/_deneme/409")
    assert yanit.status_code == 409
    assert GIZLI not in yanit.text


def test_openapi_uretilir(uygulama):
    sema = json.loads(json.dumps(uygulama.openapi()))
    assert "/sistem/saglik" in sema["paths"]
    kimlikler = [uc["operationId"] for yol in sema["paths"].values() for uc in yol.values()]
    assert len(kimlikler) == len(set(kimlikler))


def test_etkilesimli_belge_sayfalari_kapali(istemci):
    assert istemci.get("/docs").status_code == 404
    assert istemci.get("/redoc").status_code == 404


def test_cors_yalnizca_web_arayuzune_acik(istemci):
    def izin(kaynak: str) -> str | None:
        return istemci.get("/sistem/saglik", headers={"Origin": kaynak}).headers.get("access-control-allow-origin")

    assert izin("http://localhost:3000") == "http://localhost:3000"
    assert izin("http://kotu.example") is None


@pytest.mark.filterwarnings("ignore:.*found in sys.modules.*:RuntimeWarning")
def test_sunucu_yalnizca_loopback_dinler(ortam):
    cagrilar = []
    ortam.setattr(uvicorn, "run", lambda *_, **secenek: cagrilar.append(secenek))
    runpy.run_module("app.main", run_name="__main__")
    assert [(c["host"], c["port"]) for c in cagrilar] == [("127.0.0.1", 8000)]
