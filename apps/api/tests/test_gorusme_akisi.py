"""Uçtan uca demo akışı: yükleme, kart, acil uyarı, veli onayı (ADR-048; CLAUDE.md 4. bölüm)."""

from __future__ import annotations

import io

import numpy as np
import pytest
import soundfile as sf

from app.ai.mock_veri import demo_sesi, gorusme_al, gorusmeler, varlik_sozlugu
from app.models import AcilUyari, Kart
from app.services.gorusme import model_seti
from app.services.sinyal.ses_uyarisi import uyaran_sinyal
from test_auth_rbac import KOKEN, giris, oturumlu, uygulama_demo, yeni_istemci  # noqa: F401


def wav(senaryo: str, no: int = 1) -> bytes:
    tampon = io.BytesIO()
    sf.write(tampon, demo_sesi(gorusme_al(senaryo, no)), 16_000, format="WAV", subtype="PCM_16")
    return tampon.getvalue()


def yukle(istemci, ogrenci_id: int, veri: bytes):
    return istemci.post(
        "/rehber/gorusmeler", data={"ogrenci_id": ogrenci_id}, files={"ses": ("g.wav", veri, "audio/wav")}, headers=KOKEN
    )


def detay(istemci, ogrenci_id: int, senaryo: str, no: int = 1) -> dict:
    yanit = yukle(istemci, ogrenci_id, wav(senaryo, no))
    assert yanit.status_code == 201, yanit.text
    yanit = istemci.get(f"/rehber/gorusmeler/{yanit.json()['gorusme_id']}")
    assert yanit.status_code == 200, yanit.text
    return yanit.json()


def kod(yanit) -> str:
    return yanit.json()["kod"]


def talep_ac(istemci, ogrenci_id=1):
    return istemci.post(
        "/rehber/veli-talepleri", json={"ogrenci_id": ogrenci_id, "destek_turu": "okula_uyum"}, headers=KOKEN
    )


AKSIYON = {"oncelikli_destek": "oncelikli", "olagan_takip": "olagan", "yetersiz_veri": "yetersiz"}


@pytest.mark.parametrize("senaryo", sorted({g.senaryo_id for g in gorusmeler()}))
def test_senaryonun_karti_beklenen_oneriyi_verir(oturumlu, senaryo):
    rehber = oturumlu("rehber1")
    for g in (g for g in gorusmeler() if g.senaryo_id == senaryo):
        d = detay(rehber, 1, senaryo, g.gorusme_no)
        assert d["durum"] == "hazir"
        assert {u["kategori"] for u in d["acil"]} == set(g.beklenen["acil_kategoriler"])
        kart = d["kart"]
        belirgin = {"ses" if s["ad"] == "akustik" else "metin" for s in kart["eksen1"]["sinyaller"] if s["belirgin"]}
        assert belirgin == set(g.beklenen["belirgin_gruplar"]) - {"okul_verisi"}
        assert kart["eksen3"]["aksiyon"] == AKSIYON[g.beklenen["kart"]]
        assert kart["eksen1"]["uyumsuzluk"] is g.beklenen["uyumsuzluk"]
        assert kart["eksen2"]["kalibrasyon"] == g.beklenen["kalibrasyon"]
        metin = " ".join(b["metin_maskeli"] for b in d["bolumler"])
        assert not [ad for ad in varlik_sozlugu() if ad in metin]


def test_ham_metin_ve_ses_diske_yazilmaz(oturumlu, vt_yolu):
    detay(oturumlu("rehber1"), 1, "acil-1")
    ham = b"".join(p.read_bytes() for p in vt_yolu.parent.rglob("*") if p.is_file())
    assert "Berfu".encode() not in ham and b"RIFF" not in ham


def test_acil_uyari_veli_mesajini_kapatir_ve_vaka_kapaninca_acar(oturumlu):
    rehber = oturumlu("rehber1")
    bekleyen = talep_ac(rehber).json()["talep_id"]
    detay(rehber, 1, "acil-1")
    uyarilar = rehber.get("/rehber/acil").json()
    assert uyarilar and all(u["gorunum"] == "atanmis" and u["gorusme_id"] for u in uyarilar)
    assert kod(talep_ac(rehber)) == "acil_vaka_veli"
    onay = rehber.post(f"/rehber/veli-talepleri/{bekleyen}/onayla", json={"metin": "Merhaba, kısa bir görüşme yapalım."}, headers=KOKEN)
    assert onay.status_code == 409
    assert oturumlu("veli1").get("/veli/mesajlar").json() == []
    for u in uyarilar:
        assert rehber.post(f"/rehber/acil/{u['id']}/goruldu", headers=KOKEN).status_code == 204
    assert kod(talep_ac(rehber)) == "acil_vaka_veli"  # görüldü demek kapandı demek değildir
    kapat = "/rehber/ogrenciler/1/acil-vaka/kapat"
    assert rehber.post(kapat, json={"gerekce": "kısa"}, headers=KOKEN).status_code == 422
    assert rehber.post(kapat, json={"gerekce": "Koruma süreci tamamlandı."}, headers=KOKEN).status_code == 204
    assert rehber.get("/rehber/acil").json() == []
    assert talep_ac(rehber).status_code == 201


def test_ses_tonu_uyarisi_rehbere_duser_ve_gorulunce_kapanir(oturumlu):
    rehber = oturumlu("rehber1")
    for no in (1, 2):
        assert detay(rehber, 2, "kotulesen-1", no)["ses_uyarisi"] == "yok"
    assert rehber.get("/rehber/ses-uyarilari").json() == []
    d = detay(rehber, 2, "kotulesen-1", 3)
    assert d["ses_uyarisi"] == "yeni"
    (u,) = rehber.get("/rehber/ses-uyarilari").json()
    assert u["gorusme_id"] == d["id"] and u["kanit"] and u["metin_belirgin"] is True
    uc = f"/rehber/gorusmeler/{d['id']}/ses-uyarisi/goruldu"
    diger = oturumlu("rehber2")
    assert diger.get("/rehber/ses-uyarilari").json() == []
    assert diger.post(uc, headers=KOKEN).status_code == 404
    for ad in ("veli2", "ogrenci2"):
        istemci = oturumlu(ad)
        assert istemci.get("/rehber/ses-uyarilari").status_code == 403
        assert istemci.post(uc, headers=KOKEN).status_code == 403
    assert rehber.post(uc, headers=KOKEN).status_code == 204
    assert rehber.get("/rehber/ses-uyarilari").json() == []
    assert rehber.get(f"/rehber/gorusmeler/{d['id']}").json()["ses_uyarisi"] == "goruldu"


def test_ses_tonu_tek_basina_uyarir_ama_oncelik_baslatmaz(oturumlu):
    rehber = oturumlu("rehber1")
    d = detay(rehber, 1, "uyumsuzluk-1")
    (u,) = rehber.get("/rehber/ses-uyarilari").json()
    assert u["metin_belirgin"] is False and d["kart"]["eksen3"]["aksiyon"] == "olagan"


@pytest.mark.parametrize("degisen", [{"belirgin": False}, {"guvenilir": False}, {"durum": "kapali", "belirgin": False}])
def test_guveni_dusuk_veya_belirsiz_sapma_uyarmaz(degisen):
    ses = {"ad": "akustik", "durum": "hazir", "belirgin": True, "guvenilir": True}
    kart = lambda s: Kart(gorusme_id=1, rubric_surumu="x", eksen1_json={"sinyaller": [s]}, eksen2_json={}, eksen3_json={})  # noqa: E731
    assert uyaran_sinyal(kart(ses)) and uyaran_sinyal(kart(ses | degisen)) is None
    assert uyaran_sinyal(None) is None


def test_veli_yalniz_onaylanan_mesaji_gorur(oturumlu):
    rehber, veli = oturumlu("rehber1"), oturumlu("veli1")
    talep = talep_ac(rehber).json()["talep_id"]
    assert veli.get("/veli/mesajlar").json() == []
    (satir,) = rehber.get("/rehber/veli-talepleri").json()
    assert satir["durum"] == "onay_bekliyor" and "Defne" in satir["metin"] and satir["uretici"] == "sablon"
    uc = f"/rehber/veli-talepleri/{talep}/onayla"
    assert kod(rehber.post(uc, json={"metin": "Merhaba, çocuğunuz yalan söylüyor, görüşelim."}, headers=KOKEN)) == "uygunsuz_ifade"
    assert oturumlu("rehber2").post(uc, json={"metin": satir["metin"]}, headers=KOKEN).status_code == 404
    assert rehber.post(uc, json={"metin": satir["metin"]}, headers=KOKEN).status_code == 204
    assert kod(rehber.post(uc, json={"metin": satir["metin"]}, headers=KOKEN)) == "talep_kapandi"
    (mesaj,) = veli.get("/veli/mesajlar").json()
    assert set(mesaj) == {"id", "ogrenci_ad", "gonderen", "metin", "zaman"}
    assert mesaj["metin"] == satir["metin"]
    assert oturumlu("veli2").get("/veli/mesajlar").json() == []


def test_yukleme_reddedilen_durumlar(oturumlu):
    rehber = oturumlu("rehber1")
    assert kod(yukle(rehber, 3, wav("olagan-1"))) == "riza_yok"
    assert yukle(rehber, 6, wav("olagan-1")).status_code == 404  # başka rehberin öğrencisi
    assert kod(yukle(rehber, 1, b"ses degil")) == "ses_okunamadi"
    tampon = io.BytesIO()
    sf.write(tampon, np.random.default_rng(1).normal(0, 0.1, 48_000), 16_000, format="WAV")
    assert kod(yukle(rehber, 1, tampon.getvalue())) == "demo_sesi_degil"
    assert talep_ac(rehber, 5).status_code == 409  # reşit öğrenci


def test_baska_rehber_ve_rol_gorusmeyi_gormez(oturumlu):
    no = detay(oturumlu("rehber1"), 1, "acil-1")["id"]
    diger = oturumlu("rehber2")
    assert diger.get(f"/rehber/gorusmeler/{no}").status_code == 404
    assert diger.get("/rehber/acil").json() == []  # süre dolmadan yedeğe düşmez
    for ad in ("veli1", "ogrenci1"):
        istemci = oturumlu(ad)
        assert istemci.get(f"/rehber/gorusmeler/{no}").status_code == 403
        assert istemci.get("/rehber/acil").status_code == 403


def test_suresi_dolan_uyari_yedege_yalniz_uyari_olarak_duser(oturumlu, vt_yolu):
    from datetime import timedelta

    from sqlmodel import select

    from app.db import yazma_islemi
    from app.models.ortak import simdi

    detay(oturumlu("rehber1"), 1, "acil-1")
    with yazma_islemi() as vt:
        for u in vt.exec(select(AcilUyari)):
            u.zaman = simdi() - timedelta(minutes=20)
            vt.add(u)
    satirlar = oturumlu("rehber2").get("/rehber/acil").json()
    assert satirlar and all(s["gorunum"] == "yedek" and s["gorusme_id"] is None for s in satirlar)


def test_kart_adimi_bozulsa_da_acil_uyari_kalir(oturumlu, monkeypatch):
    m = model_seti.modeller()

    def patla(*_):
        raise RuntimeError("deneme")

    monkeypatch.setattr(type(m.ner), "bul", patla)
    rehber = oturumlu("rehber1")
    d = detay(rehber, 1, "acil-1")
    assert d["durum"] == "hata" and d["kart"] is None and d["acil"]
    assert rehber.get("/rehber/acil").json()


def test_akustik_riza_yoksa_ses_tonu_calismaz(oturumlu, ayar_degistir, demo_verisi, ham):
    ham.execute("UPDATE riza SET durum='geri_cekildi' WHERE tur='akustik_analiz'")
    d = detay(oturumlu("rehber1"), 1, "acil-1")
    assert d["kart"]["eksen1"]["sinyaller"][0]["durum"] == "kapali"
    assert d["kart"]["eksen3"]["aksiyon"] == "olagan" and d["acil"]


def test_cihaz_cerezi_baska_hesapta_ortak_sinirdan_muaf_degil(yeni_istemci):
    tanidik = yeni_istemci()
    assert giris(tanidik, "rehber1").status_code == 200
    for i in range(59):
        assert giris(tanidik, f"olmayan{i}", "x").status_code == 401
    assert giris(tanidik, "rehber2").status_code == 429
    assert giris(tanidik, "rehber1").status_code == 200


def test_ogrenci_yalniz_tarih_ve_onayli_ozet_gorur(oturumlu):
    detay(oturumlu("rehber1"), 1, "acil-1")
    satirlar = oturumlu("ogrenci1").get("/ogrenci/gorusmelerim").json()
    assert len(satirlar) == 3 and all(set(s) == {"id", "tarih", "ozet"} for s in satirlar)
    assert satirlar[0]["ozet"] is None
