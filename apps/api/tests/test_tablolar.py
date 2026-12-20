"""Veritabanının kendi koruduğu kurallar (docs/04, 3.4 ve 4)."""

import sqlite3
from datetime import UTC, datetime, timedelta, timezone

import pytest
from sqlalchemy.exc import IntegrityError, StatementError
from sqlmodel import Session, SQLModel

from app.db import motor, tablolari_olustur
from app.models import (
    AcilUyari,
    AnahtarAmaci,
    AnahtarDurumu,
    Gorusme,
    GorusmeDurumu,
    Hedef,
    Is,
    IsAdimi,
    KasaAnahtar,
    KasaToken,
    Riza,
    RizaDurumu,
    RizaTuru,
    RizaVeren,
    TalepDurumu,
    UyariKaynagi,
    VeliTalebi,
)

ZAMAN = datetime(2026, 1, 5, 9, 30, tzinfo=UTC)


def ekle(*satirlar: SQLModel) -> int:
    with Session(motor()) as oturum:
        oturum.add_all(satirlar)
        oturum.commit()
        return satirlar[-1].id


def reddedilir(satir: SQLModel, kisit: str) -> None:
    """Satır, beklenen kısıt yüzünden reddedilir (başka bir eksik yüzünden değil)."""
    with pytest.raises(IntegrityError, match=kisit):
        ekle(satir)


@pytest.fixture
def ogrenci(kisi) -> int:
    return kisi("ogrenci")


@pytest.fixture
def rehber(kisi) -> int:
    return kisi("rehber")


@pytest.fixture
def gorusme(ogrenci, rehber) -> int:
    return ekle(Gorusme(ogrenci_id=ogrenci, rehber_id=rehber, tarih=ZAMAN, durum=GorusmeDurumu.YUKLENDI))


# --- SQLite ayarları ---


def test_sqlite_ayarlari_her_baglantida_acik(veritabani):
    with motor().connect() as ilk, motor().connect() as ikinci:
        for baglanti in (ilk, ikinci):
            degerler = {
                ad: baglanti.exec_driver_sql(f"PRAGMA {ad}").scalar()
                for ad in ("journal_mode", "foreign_keys", "secure_delete")
            }
            assert degerler == {"journal_mode": "wal", "foreign_keys": 1, "secure_delete": 1}


def test_silinen_deger_dosyada_kalmaz(ogrenci, veritabani):
    """secure_delete ve WAL kontrol noktası: silinen DEK'in baytları diskten gider (docs/04 3.4)."""
    iz = b"SILINECEK-DEK-" + b"\xa5" * 32

    def diskte() -> bool:
        motor().dispose()  # son bağlantı kapanınca SQLite kontrol noktası yapar
        return any(iz in dosya.read_bytes() for dosya in veritabani.parent.glob("kopru.db*"))

    numara = ekle(KasaAnahtar(ogrenci_id=ogrenci, amac=AnahtarAmaci.SES, dek_sarili=iz))
    assert diskte()
    with Session(motor()) as oturum:
        oturum.delete(oturum.get(KasaAnahtar, numara))
        oturum.commit()
    assert not diskte()


def test_tablolari_olusturma_yinelenebilir(ogrenci):
    ekle(Hedef(ogrenci_id=ogrenci, metin="x"))
    tablolari_olustur()
    with Session(motor()) as oturum:
        assert oturum.get(Hedef, 1).metin == "x"


# --- Rıza ---


def _riza(ogrenci: int, veren_id: int, **ek) -> Riza:
    return Riza(ogrenci_id=ogrenci, veren_id=veren_id, **{"tur": RizaTuru.SES_KAYDI, "veren": RizaVeren.VELI, **ek})


def test_ayni_kisinin_gecerli_rizasi_turde_tektir(ogrenci, kisi):
    veli, veli2 = kisi("veli"), kisi("veli")
    ekle(_riza(ogrenci, veli), _riza(ogrenci, veli2), _riza(ogrenci, veli, tur=RizaTuru.OLCEK))
    reddedilir(_riza(ogrenci, veli), "UNIQUE constraint failed: riza")


def test_geri_cekilen_riza_kalir_ve_yenisi_verilebilir(ogrenci, kisi):
    veli = kisi("veli")
    cekilmis = {"durum": RizaDurumu.GERI_CEKILDI, "geri_cekme_zamani": ZAMAN}
    ekle(_riza(ogrenci, veli, **cekilmis), _riza(ogrenci, veli, **cekilmis), _riza(ogrenci, veli))
    reddedilir(_riza(ogrenci, veli), "UNIQUE constraint failed: riza")


# --- Acil uyarı ---


def _uyari(ogrenci: int, **ek) -> AcilUyari:
    return AcilUyari(
        ogrenci_id=ogrenci, **{"kaynak": UyariKaynagi.SEGMENT, "kural_kodu": "K1", "kural_surumu": "v1", **ek}
    )


def test_ayni_bolum_ve_kural_ikinci_uyari_acmaz(ogrenci, gorusme):
    ekle(
        _uyari(ogrenci, gorusme_id=gorusme, sira=0),
        _uyari(ogrenci, gorusme_id=gorusme, sira=0, kural_kodu="K2"),
        _uyari(ogrenci, gorusme_id=gorusme, sira=1),
    )
    reddedilir(
        _uyari(ogrenci, gorusme_id=gorusme, sira=0, kural_surumu="v2"), "UNIQUE constraint failed: acil_uyari"
    )


@pytest.mark.parametrize("eksik", ["gorusme_id", "sira"])
def test_bolum_uyarisinin_yeri_bos_olamaz(ogrenci, gorusme, eksik):
    """NULL, tekrar engelini atlatırdı."""
    reddedilir(_uyari(ogrenci, **{"gorusme_id": gorusme, "sira": 0, eksik: None}), "ck_acil_uyari_segment")


@pytest.mark.parametrize("kaynak", [k for k in UyariKaynagi if k is not UyariKaynagi.SEGMENT])
def test_yazili_kaynaklar_gorusmesiz_uyari_acabilir(ogrenci, kaynak):
    """Vakası henüz açılmamış ve görüşmesi olmayan uyarı kaybolmamalı."""
    ekle(_uyari(ogrenci, kaynak=kaynak, kaynak_id=1))


# --- Kasa ---


def _anahtar(ogrenci: int, **ek) -> KasaAnahtar:
    return KasaAnahtar(ogrenci_id=ogrenci, **{"amac": AnahtarAmaci.KASA, "dek_sarili": b"dek", **ek})


def test_silinen_anahtarda_dek_kalamaz(ogrenci, ham):
    reddedilir(_anahtar(ogrenci, durum=AnahtarDurumu.SILINDI), "ck_kasa_anahtar_dek")
    ekle(_anahtar(ogrenci))
    with pytest.raises(sqlite3.IntegrityError, match="ck_kasa_anahtar_dek"):
        ham.execute("UPDATE kasa_anahtar SET durum = 'silindi'")
    ham.execute("UPDATE kasa_anahtar SET durum = 'silindi', dek_sarili = NULL")


def test_etkin_anahtar_deksiz_olamaz(ogrenci):
    reddedilir(_anahtar(ogrenci, dek_sarili=None), "ck_kasa_anahtar_dek")


def test_amac_basina_tek_etkin_anahtar(ogrenci, kisi):
    ekle(*(_anahtar(ogrenci, amac=amac) for amac in AnahtarAmaci), _anahtar(kisi("ogrenci")))
    for amac in AnahtarAmaci:
        reddedilir(_anahtar(ogrenci, amac=amac), "UNIQUE constraint failed: kasa_anahtar")


def test_silinen_anahtardan_sonra_yenisi_uretilebilir(ogrenci):
    silinmis = {"durum": AnahtarDurumu.SILINDI, "dek_sarili": None}
    ekle(_anahtar(ogrenci, **silinmis), _anahtar(ogrenci, **silinmis), _anahtar(ogrenci))


def test_silinen_token_numarasi_yeniden_kullanilmaz(ogrenci, gorusme):
    def token() -> int:
        return ekle(
            KasaToken(ogrenci_id=ogrenci, token="[AKRAN_1]", tur="akran", deger_sifreli=b"x", gorusme_id=gorusme)
        )

    ilk = token()
    with Session(motor()) as oturum:
        oturum.delete(oturum.get(KasaToken, ilk))
        oturum.commit()
    assert token() > ilk


# --- Veli talebi, iş kuyruğu ---


def test_talep_onay_bekleyerek_baslar(ogrenci):
    numara = ekle(VeliTalebi(ogrenci_id=ogrenci, girdi_json={}))
    with Session(motor()) as oturum:
        assert oturum.get(VeliTalebi, numara).durum is TalepDurumu.ONAY_BEKLIYOR


@pytest.mark.parametrize("eksik", ["onaylanan_metin", "onaylayan_id"])
def test_onaylayan_ve_metin_olmadan_onaylanamaz(ogrenci, rehber, ham, eksik):
    tam = {
        "ogrenci_id": ogrenci,
        "girdi_json": {},
        "durum": TalepDurumu.ONAYLANDI,
        "onaylanan_metin": "Görüşmeye bekleriz.",
        "onaylayan_id": rehber,
    }
    reddedilir(VeliTalebi(**{**tam, eksik: None}), "ck_veli_talebi_onay")
    ekle(VeliTalebi(**tam))
    with pytest.raises(sqlite3.IntegrityError, match="ck_veli_talebi_onay"):
        ham.execute(f"UPDATE veli_talebi SET {eksik} = NULL")


def test_gorusmede_adim_basina_tek_is(gorusme):
    ekle(*(Is(gorusme_id=gorusme, adim=adim) for adim in IsAdimi))
    reddedilir(Is(gorusme_id=gorusme, adim=IsAdimi.KART), "UNIQUE constraint failed: is")


# --- Yabancı anahtarlar, seçenekler, zaman ---


def test_olmayan_ogrenciye_kayit_acilmaz(ogrenci, rehber):
    yok = ogrenci + 1000
    for satir in (
        Hedef(ogrenci_id=yok, metin="x"),
        _riza(yok, rehber),
        _anahtar(yok),
        _uyari(yok, kaynak=UyariKaynagi.OLCEK),
        Gorusme(ogrenci_id=yok, rehber_id=rehber, tarih=ZAMAN, durum=GorusmeDurumu.YUKLENDI),
        Is(gorusme_id=yok, adim=IsAdimi.KART),
    ):
        reddedilir(satir, "FOREIGN KEY")


def test_numara_sutunlari_yabanci_anahtardir():
    """Yeni tabloda `_id` sütunu bağsız kalmasın; istisnalar bilinçlidir."""
    bagsiz = {
        f"{tablo.name}.{sutun.name}"
        for tablo in SQLModel.metadata.tables.values()
        for sutun in tablo.columns
        if sutun.name.endswith("_id") and not sutun.foreign_keys
    }
    assert bagsiz == {"kasa_denetim.token_id", "acil_uyari.kaynak_id"}


def test_liste_disi_durum_veritabaninda_da_reddedilir(ogrenci, ham):
    ekle(_anahtar(ogrenci))
    for komut in (
        "UPDATE kasa_anahtar SET amac = 'uydurma'",
        "UPDATE ogrenci SET yas_grubu = 'uydurma'",
        "UPDATE kullanici SET rol = 'yonetici'",
    ):
        with pytest.raises(sqlite3.IntegrityError, match="CHECK"):
            ham.execute(komut)


def test_zaman_utc_saklanir_ve_dilimsiz_zaman_reddedilir(ogrenci, rehber):
    istanbul = ZAMAN.astimezone(timezone(timedelta(hours=3)))
    satir = {"ogrenci_id": ogrenci, "rehber_id": rehber, "durum": GorusmeDurumu.HAZIR}
    numara = ekle(Gorusme(tarih=istanbul, **satir))
    with Session(motor()) as oturum:
        okunan = oturum.get(Gorusme, numara).tarih
    assert okunan == ZAMAN
    assert okunan.utcoffset() == timedelta(0)
    with pytest.raises(StatementError, match="Saat dilimi"):
        ekle(Gorusme(tarih=ZAMAN.replace(tzinfo=None), **satir))


# --- Sızıntı ---


def test_veritabani_hatasi_degerleri_icermez(ogrenci):
    with pytest.raises(IntegrityError) as hata:
        ekle(Hedef(ogrenci_id=ogrenci + 1000, metin="gizli cümle"))
    assert "gizli cümle" not in str(hata.value)


def test_hassas_sutunlar_repr_disinda():
    bakilan = 0
    for esleme in SQLModel._sa_registry.mappers:
        model = esleme.class_
        for ad, alan in model.model_fields.items():
            if ad.endswith(("_sifreli", "_sarili")) or ad == "parola_ozeti":
                bakilan += 1
                assert alan.repr is False, f"{model.__name__}.{ad}"
    assert bakilan >= 10


def test_kimlik_numarasi_sutunu_yoktur():
    sutunlar = {s.name for t in SQLModel.metadata.tables.values() for s in t.columns}
    assert len(sutunlar) > 50
    assert not [s for s in sutunlar if s.startswith("tc") or "kimlik" in s]
