"""Hash zincirli denetim kaydı: yalnızca ekleme, kurcalama tespiti, eşzamanlı yazma."""

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.db import motor, yazma_islemi
from app.models import DenetimEylemi, DenetimLog, KasaDenetim
from app.services.denetim import ILK_OZET, _ozet, dogrula, kaydet, zincire_ekle

ADET = 5
ZINCIRLER = {"denetim_log": DenetimLog, "kasa_denetim": KasaDenetim}


def _durum(zincir=DenetimLog):
    with Session(motor()) as oturum:
        return dogrula(oturum, zincir)


def _kaydet(n: int) -> None:
    with yazma_islemi() as oturum:
        kaydet(oturum, kisi_id=None, eylem=DenetimEylemi.SES_DINLEME, hedef=f"gorusme:{n}")


@pytest.fixture
def zincirler(kisi):
    """Her iki zincirde beşer geçerli kayıt."""
    rehber, ogrenci = kisi("rehber"), kisi("ogrenci")
    for n in range(1, ADET + 1):
        with yazma_islemi() as oturum:
            kaydet(oturum, kisi_id=rehber, eylem=DenetimEylemi.KASA_ACMA, hedef=f"ogrenci:{n}")
            zincire_ekle(
                oturum,
                KasaDenetim(kisi_id=rehber, ogrenci_id=ogrenci, token_id=n, gerekce="Veliyi aramak için ad gerekli"),
            )
    for zincir in ZINCIRLER.values():
        assert (_durum(zincir).gecerli, _durum(zincir).adet) == (True, ADET)


def test_bos_zincir_gecerlidir(veritabani):
    durum = _durum()
    assert (durum.gecerli, durum.adet, durum.son_ozet, durum.bozuk_id) == (True, 0, ILK_OZET, None)


def test_kayitlar_birbirine_baglanir(zincirler):
    with Session(motor()) as oturum:
        kayitlar = oturum.scalars(select(DenetimLog).order_by(DenetimLog.id)).all()
    assert [k.id for k in kayitlar] == list(range(1, ADET + 1))
    assert [k.onceki_ozet for k in kayitlar] == [ILK_OZET, *(k.ozet for k in kayitlar[:-1])]
    assert all(len(k.ozet) == 64 for k in kayitlar)
    assert _durum().son_ozet == kayitlar[-1].ozet


def test_yazma_islemi_disinda_eklenmez(veritabani):
    with Session(motor()) as oturum:
        with pytest.raises(RuntimeError, match="yazma_islemi"):
            kaydet(oturum, kisi_id=None, eylem=DenetimEylemi.SES_DINLEME, hedef="gorusme:1")
        oturum.execute(text("SELECT 1"))  # sıradan bir işlem açıkken de
        with pytest.raises(RuntimeError, match="yazma_islemi"):
            kaydet(oturum, kisi_id=None, eylem=DenetimEylemi.SES_DINLEME, hedef="gorusme:1")
        oturum.commit()
    assert _durum().adet == 0


def test_islem_geri_alinirsa_kayit_da_geri_alinir(veritabani):
    _kaydet(1)
    once = _durum()
    with pytest.raises(LookupError), yazma_islemi() as oturum:
        kaydet(oturum, kisi_id=None, eylem=DenetimEylemi.SES_DINLEME, hedef="gorusme:2")
        raise LookupError
    assert _durum() == once
    _kaydet(3)
    assert (_durum().gecerli, _durum().adet) == (True, 2)


SAHTE_OZET = "'" + "a" * 64 + "'"
KURCALAMA = [
    ("denetim_log", "kisi_id", "NULL"),
    ("denetim_log", "kisi_id", "99"),
    ("denetim_log", "eylem", "'ses_dinleme'"),
    ("denetim_log", "hedef", "'ogrenci:999'"),
    ("denetim_log", "hedef", "hedef || ' '"),
    ("denetim_log", "zaman", "'2020-01-01 00:00:00.000000'"),
    ("denetim_log", "zaman", "'tarih degil'"),
    ("denetim_log", "onceki_ozet", SAHTE_OZET),
    ("denetim_log", "ozet", SAHTE_OZET),
    ("denetim_log", "id", "77"),
    ("kasa_denetim", "kisi_id", "99"),
    ("kasa_denetim", "ogrenci_id", "99"),
    ("kasa_denetim", "token_id", "99"),
    ("kasa_denetim", "gerekce", "'Başka bir gerekçe yazıldı buraya'"),
    ("kasa_denetim", "zaman", "'2020-01-01 00:00:00.000000'"),
    ("kasa_denetim", "onceki_ozet", SAHTE_OZET),
    ("kasa_denetim", "ozet", SAHTE_OZET),
    ("kasa_denetim", "id", "77"),
]


@pytest.mark.parametrize("sira", [1, 3, ADET], ids=["ilk", "orta", "son"])
@pytest.mark.parametrize(("tablo", "sutun", "deger"), KURCALAMA)
def test_degistirilen_kayit_yakalanir(zincirler, ham, tablo, sutun, deger, sira):
    assert ham.execute(f"UPDATE {tablo} SET {sutun} = {deger} WHERE id = {sira}").rowcount == 1
    durum = _durum(ZINCIRLER[tablo])
    assert (durum.gecerli, durum.adet) == (False, sira - 1)
    if sutun != "id":
        assert durum.bozuk_id == sira


def test_kurcalama_listesi_butun_sutunlari_kapsar():
    for tablo, zincir in ZINCIRLER.items():
        assert {s for t, s, _ in KURCALAMA if t == tablo} == set(zincir.__table__.columns.keys())


@pytest.mark.parametrize("sira", [1, 3])
def test_aradan_silinen_kayit_yakalanir(zincirler, ham, sira):
    ham.execute(f"DELETE FROM denetim_log WHERE id = {sira}")
    durum = _durum()
    assert (durum.gecerli, durum.adet, durum.bozuk_id) == (False, sira - 1, sira + 1)


def test_silinip_numaralari_kaydirilan_zincir_yakalanir(zincirler, ham):
    ham.execute("DELETE FROM denetim_log WHERE id = 3")
    ham.execute("UPDATE denetim_log SET id = 3 WHERE id = 4")
    ham.execute("UPDATE denetim_log SET id = 4 WHERE id = 5")
    assert not _durum().gecerli


def test_yer_degistiren_kayitlar_yakalanir(zincirler, ham):
    for eski, yeni in ((2, 90), (3, 2), (90, 3)):
        ham.execute(f"UPDATE denetim_log SET id = {yeni} WHERE id = {eski}")
    assert not _durum().gecerli


def test_ozeti_yeniden_hesaplanan_ara_kayit_yakalanir(zincirler, ham):
    """Değiştirilen satırın özeti düzeltilse de sonraki satır eski özete bağlıdır."""
    ham.execute("UPDATE denetim_log SET hedef = 'ogrenci:999' WHERE id = 3")
    with motor().connect() as baglanti:
        satir = baglanti.execute(select(DenetimLog.__table__).where(DenetimLog.id == 3)).mappings().one()
    ham.execute("UPDATE denetim_log SET ozet = ? WHERE id = 3", (_ozet("denetim_log", dict(satir)),))
    durum = _durum()
    assert (durum.gecerli, durum.bozuk_id) == (False, 4)


def test_sahte_kayit_eklenirse_yakalanir(zincirler, ham):
    ham.execute(
        "INSERT INTO denetim_log (id, zaman, onceki_ozet, ozet, kisi_id, eylem, hedef)"
        " SELECT 6, zaman, ozet, 'sahte', kisi_id, eylem, hedef FROM denetim_log WHERE id = 5"
    )
    durum = _durum()
    assert (durum.gecerli, durum.bozuk_id) == (False, 6)


def test_sondan_silme_adet_ve_son_ozetle_anlasilir(zincirler, ham):
    """Bilinen sınır: zincir tek başına göstermez; saklanan adet ve son özet karşılaştırılır."""
    once = _durum()
    ham.execute(f"DELETE FROM denetim_log WHERE id = {ADET}")
    sonra = _durum()
    assert sonra.gecerli
    assert sonra.adet == once.adet - 1
    assert sonra.son_ozet != once.son_ozet


def test_zincir_catallanamaz(zincirler, ham):
    with pytest.raises(sqlite3.IntegrityError, match="onceki_ozet"):
        ham.execute(
            "INSERT INTO denetim_log (id, zaman, onceki_ozet, ozet, eylem, hedef)"
            " SELECT 6, zaman, onceki_ozet, 'x', eylem, hedef FROM denetim_log WHERE id = 5"
        )


def test_olmayan_kisiyle_kayit_eklenmez(veritabani):
    with pytest.raises(IntegrityError), yazma_islemi() as oturum:
        kaydet(oturum, kisi_id=12345, eylem=DenetimEylemi.SES_DINLEME, hedef="gorusme:1")
    assert _durum().adet == 0


def test_es_zamanli_is_parcaciklari(veritabani):
    sayi, tekrar = 8, 5
    engel = Barrier(sayi)

    def yaz(n: int) -> None:
        engel.wait(timeout=10)
        for t in range(tekrar):
            _kaydet(n * 100 + t)

    with ThreadPoolExecutor(sayi) as havuz:
        list(havuz.map(yaz, range(sayi)))  # parçacıktaki hata burada yükselir
    assert (_durum().gecerli, _durum().adet) == (True, sayi * tekrar)


SUREC_KODU = """
import sys
from app.db import motor, yazma_islemi
from app.models import DenetimEylemi
from app.services.denetim import kaydet
motor().connect().close()
print("hazir", flush=True)
sys.stdin.readline()
for n in range(10):
    with yazma_islemi() as oturum:
        kaydet(oturum, kisi_id=None, eylem=DenetimEylemi.SES_DINLEME, hedef=f"gorusme:{n}")
"""


def test_es_zamanli_surecler(veritabani, alt_surec):
    """API ve işçi ayrı süreçlerdir; aynı zincire yazarlar."""
    surecler = [alt_surec("-c", SUREC_KODU) for _ in range(3)]
    for surec in surecler:
        assert surec.stdout.readline().strip() == "hazir", surec.stderr.read()
    for surec in surecler:
        surec.stdin.write("basla\n")
        surec.stdin.flush()
    for surec in surecler:
        _, hata = surec.communicate(timeout=60)
        assert surec.returncode == 0, hata
    assert (_durum().gecerli, _durum().adet) == (True, 30)
