"""Demo verisi (docs/04, 10. bölüm)."""

import re
import sqlite3

import pytest
from sqlmodel import Session, select

from app.db import motor
from app.guvenlik import alan_coz
from app.models import Gorusme, GorusmeTuru, Hedef, Kullanici, Ogrenci, Olcek, Riza, RizaVeren, Rol, YasGrubu
from app.seed import OGRENCILER, PAROLALAR, REHBERLER, VELILER, seed_yukle

KIMLIK_NO = re.compile(r"(?<!\d)\d{11}(?!\d)")


def _dokum(yol) -> dict[str, list]:
    baglanti = sqlite3.connect(yol)
    try:
        tablolar = [a for (a,) in baglanti.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
        return {t: baglanti.execute(f'SELECT * FROM "{t}" ORDER BY rowid').fetchall() for t in tablolar}
    finally:
        baglanti.close()


@pytest.fixture
def oturum(demo_verisi):
    with Session(motor()) as acik:
        yield acik


def test_demo_onayi_olmadan_calismaz(alt_surec, ayar_degistir, vt_yolu):
    ayar_degistir(DEMO_MODE="false")
    surec = alt_surec("-m", "app.seed")
    cikti, hata = surec.communicate(timeout=60)
    assert surec.returncode == 1
    assert "--demo" in hata
    assert not vt_yolu.exists()
    assert not [p for p in PAROLALAR.values() if p in cikti + hata]


def test_komut_satiri_iki_kez_calisinca_veri_ayni_kalir(alt_surec, ayar_degistir, vt_yolu):
    ayar_degistir(DEMO_MODE="false")
    ciktilar, dokumler = [], []
    for _ in range(2):
        surec = alt_surec("-m", "app.seed", "--demo")
        cikti, hata = surec.communicate(timeout=60)
        assert surec.returncode == 0, hata
        ciktilar.append(cikti)
        dokumler.append(_dokum(vt_yolu))
    assert " 14 yeni kullanıcı" in ciktilar[0]
    assert " 0 yeni kullanıcı" in ciktilar[1]
    assert dokumler[0] == dokumler[1]
    assert not KIMLIK_NO.search("".join(ciktilar))


def test_seed_iki_kez_calisinca_degistirilen_kayda_dokunmaz(demo_verisi, ham):
    ham.execute("UPDATE kullanici SET parola_ozeti = 'degisti', aktif = 0 WHERE kullanici_adi = 'rehber1'")
    ham.execute("DELETE FROM riza WHERE id = 1")
    once = _dokum(demo_verisi)
    assert seed_yukle() == 0
    assert _dokum(demo_verisi) == once


def test_kisi_sayilari(oturum):
    roller = [k.rol for k in oturum.exec(select(Kullanici))]
    assert {rol: roller.count(rol) for rol in Rol} == {Rol.REHBER: 2, Rol.OGRENCI: 8, Rol.VELI: 4}
    ogrenciler = oturum.exec(select(Ogrenci)).all()
    assert len(ogrenciler) == 8
    assert {o.yas_grubu for o in ogrenciler} == set(YasGrubu)
    assert {o.resit_degil for o in ogrenciler} == {True, False}


def test_kilitli_rehbersiz_ve_yedekli_ornekler(oturum):
    ogrenciler = oturum.exec(select(Ogrenci)).all()
    rehberler = {oturum.get(Kullanici, o.rehber_id).kullanici_adi if o.rehber_id else None for o in ogrenciler}
    assert rehberler == {"rehber1", "rehber2", None}
    assert any(o.yedek_rehber_id for o in ogrenciler)
    for o in ogrenciler:
        assert (o.rehber_id is None) == (o.atama_zamani is None)
        assert o.yedek_rehber_id is None or o.yedek_rehber_id != o.rehber_id
        for numara in filter(None, (o.rehber_id, o.yedek_rehber_id)):
            assert oturum.get(Kullanici, numara).rol is Rol.REHBER


def test_riza_ornekleri(oturum):
    """Rızasız öğrenci var; görüşmesi olan her öğrencide gereken kişiler rıza vermiş."""
    ogrenciler = oturum.exec(select(Ogrenci)).all()
    rizalar = oturum.exec(select(Riza)).all()
    gorusmeli = {g.ogrenci_id for g in oturum.exec(select(Gorusme))}
    verenler = {o.id: {r.veren for r in rizalar if r.ogrenci_id == o.id} for o in ogrenciler}

    assert any(o.rehber_id and not verenler[o.id] for o in ogrenciler), "atanmış ama rızasız öğrenci yok"
    assert any(o.resit_degil and verenler[o.id] == {RizaVeren.OGRENCI} for o in ogrenciler), "veli onayı eksik örnek yok"
    assert gorusmeli
    for o in ogrenciler:
        if o.id in gorusmeli:
            assert verenler[o.id] == ({RizaVeren.OGRENCI, RizaVeren.VELI} if o.resit_degil else {RizaVeren.OGRENCI})
    for r in rizalar:
        beklenen = Rol.OGRENCI if r.veren is RizaVeren.OGRENCI else Rol.VELI
        assert oturum.get(Kullanici, r.veren_id).rol is beklenen


def test_gorusmeler_atanmis_rehberindir_ve_sesi_yoktur(oturum):
    gorusmeler = oturum.exec(select(Gorusme)).all()
    assert {g.tur for g in gorusmeler} == set(GorusmeTuru)
    for g in gorusmeler:
        assert g.rehber_id == oturum.get(Ogrenci, g.ogrenci_id).rehber_id
        assert g.ses_yolu is None


def test_olcekler_yer_tutucudur(oturum):
    olcekler = {o.kod: o for o in oturum.exec(select(Olcek))}
    assert {kod: o.madde_sayisi for kod, o in olcekler.items()} == {"RDO_LISE": 36, "RDO_UNIVERSITE": 60}
    for o in olcekler.values():
        numaralar = list(range(1, o.madde_sayisi + 1))
        assert [m["no"] for m in o.maddeler_json] == numaralar
        assert all("Yer tutucu" in m["metin"] for m in o.maddeler_json)
        assert sorted(n for alt in o.alt_boyutlar_json for n in alt["maddeler"]) == numaralar
        assert o.izin_durumu == "bekleniyor"
        assert "risk" not in o.ogrenci_ekran_adi.lower()


def test_ogrencinin_gordugu_metinlerde_yasakli_dil_yok(oturum):
    metinler = [g.ozet_onayli for g in oturum.exec(select(Gorusme)) if g.ozet_onayli]
    metinler += [h.metin for h in oturum.exec(select(Hedef))]
    assert metinler
    for metin in metinler:
        assert not re.search(r"yalan|risk|tehlike|depresyon|bozukluk|tanı\b", metin.lower()), metin


def test_adlar_ve_parolalar_dosyada_acik_durmaz(oturum, demo_verisi):
    adlar = {**REHBERLER, **VELILER, **{k: o.ad for k, o in OGRENCILER.items()}}
    for k in oturum.exec(select(Kullanici)):
        assert alan_coz(k.gorunen_ad_sifreli, "kullanici.gorunen_ad") == adlar[k.kullanici_adi]
        assert k.parola_ozeti.startswith("$argon2id$")
    dosya = demo_verisi.read_bytes()
    assert b"rehber1" in dosya  # arama gerçekten veriyi görüyor
    for gizli in (*adlar.values(), *PAROLALAR.values()):
        assert gizli.encode() not in dosya


def test_hicbir_yerde_kimlik_numarasi_yok(demo_verisi):
    assert KIMLIK_NO.search("no: 12345678901.")  # arama deseni çalışıyor
    bakilan = 0
    for tablo, satirlar in _dokum(demo_verisi).items():
        for deger in (d for satir in satirlar for d in satir):
            # Seed'in yazdığı tek şifreli alan görünen addır; başkası eklenirse burada çözülemez.
            metin = alan_coz(deger, "kullanici.gorunen_ad") if isinstance(deger, bytes) else str(deger)
            bakilan += 1
            assert not KIMLIK_NO.search(metin), tablo
    assert bakilan > 500
