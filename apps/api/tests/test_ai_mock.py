"""P3: yapay zekâ adaptörlerinin mock'ları (M7, M8 ön koşulu; docs/04 3. ve 4. bölüm).

Ağ ve geliştirici dosyaları conftest bekçisiyle kapalıdır; GPU ve model dosyası kullanılmaz.
"""

from __future__ import annotations

import math
import os
import socket
import subprocess
import sys

import numpy as np
import pytest

from app.ai import diarization, duygu, gomme, hizalama, mock_veri, ner, ortak, stt, vad
from app.ai.ortak import AdaptorAyari, AdaptorYuklenemedi, SesBicimiHatasi

from conftest import API

MOCK = AdaptorAyari(kip="mock")
GERCEK = AdaptorAyari(kip="gercek", model="yok", model_dizini="/olmayan/klasor")
KONUSMACILAR = {"rehber", "ogrenci", "bilinmiyor"}

FABRIKALAR = {
    "vad": (vad.vad_olustur, vad.MockVad),
    "diarization": (diarization.konusmaci_ayirici_olustur, diarization.MockKonusmaciAyirici),
    "stt": (stt.stt_olustur, stt.MockStt),
    "duygu": (duygu.duygu_olustur, duygu.MockDuygu),
    "gomme": (gomme.gomme_olustur, gomme.MockGomme),
    "ner": (ner.ner_olustur, ner.MockNer),
}

GORUSMELER = mock_veri.gorusmeler()
GORUSME_ID = [f"{g.senaryo_id}/{g.gorusme_no}" for g in GORUSMELER]


@pytest.fixture(scope="module")
def sesler() -> dict[str, np.ndarray]:
    return {f"{g.senaryo_id}/{g.gorusme_no}": mock_veri.demo_sesi(g) for g in GORUSMELER}


def _hat(ses: np.ndarray):
    v = vad.MockVad().bol(ses)
    k = diarization.MockKonusmaciAyirici().ayir(ses, v.bolumler)
    s = stt.MockStt().cevir(ses, v.bolumler)
    return v, k, s


def _sirali_ortusmesiz(araliklar, sure: float | None = None) -> None:
    onceki = -math.inf
    for bas, son in araliklar:
        assert bas < son, (bas, son)
        assert bas >= onceki - 1e-6, "örtüşme veya sırasızlık"
        assert bas >= 0
        if sure is not None:
            assert son <= sure + 1e-6
        onceki = son


# --- 1. Seçim, kip, gerçek adaptörde açık hata ---


@pytest.mark.parametrize("ad", FABRIKALAR)
def test_mock_kipi_mock_adaptor_secer(ad):
    fabrika, sinif = FABRIKALAR[ad]
    adaptor = fabrika(MOCK)
    assert isinstance(adaptor, sinif)
    durum = adaptor.durum()
    assert durum.kip == "mock" and durum.bilesen == ad
    assert adaptor.model_surumu == durum.model_surumu != ""


@pytest.mark.parametrize("ad", FABRIKALAR)
def test_gercek_kip_sessizce_mocka_dusmez(ad):
    fabrika, _ = FABRIKALAR[ad]
    with pytest.raises(AdaptorYuklenemedi) as hata:
        fabrika(GERCEK)
    assert ad in str(hata.value)


@pytest.mark.parametrize("ad", FABRIKALAR)
@pytest.mark.parametrize("kip", ["", "Mock", "sahte", "MOCK"])
def test_gecersiz_kip_hata(ad, kip):
    fabrika, _ = FABRIKALAR[ad]
    with pytest.raises(ValueError):
        fabrika(AdaptorAyari(kip=kip))


def test_demo_modu_butun_adaptorleri_mock_yapar(ayar_degistir):
    from app import config

    gercek = {f"{a.upper()}": "gercek" for a in config._ADAPTORLER}
    ayar_degistir(DEMO_MODE="true", **gercek)
    a = config.ayarlar()
    assert all(getattr(a, ad) == "mock" for ad in config._ADAPTORLER)


def test_demo_kapaliyken_gercek_secimi_korunur(ayar_degistir):
    """Yapılandırma gerçek isteği mock'a çevirmez; fabrikalar da hata verir (sessiz geçiş yok)."""
    from app import config

    ayar_degistir(DEMO_MODE="false", **{a.upper(): "gercek" for a in config._ADAPTORLER})
    a = config.ayarlar()
    for ad in config._ADAPTORLER:
        assert getattr(a, ad) == "gercek"
        fabrika, _ = FABRIKALAR[ad.removesuffix("_adaptor")]
        with pytest.raises(AdaptorYuklenemedi):
            fabrika(AdaptorAyari(kip=getattr(a, ad)))


def test_mocklar_agsiz_calisir(monkeypatch, sesler):
    """Bekçiye ek olarak soket açmayı da kapatır."""

    def yasak(*_a, **_k):
        raise AssertionError("mock adaptör ağ kullanmamalı")

    monkeypatch.setattr(socket, "socket", yasak)
    monkeypatch.setattr(socket, "create_connection", yasak)
    monkeypatch.setattr(socket, "getaddrinfo", yasak)
    ses = sesler["acil-1/1"]
    v, k, s = _hat(ses)
    ogr = [duygu.AkustikBolum(b.baslangic, b.bitis, "ogrenci") for b in k.bolumler if b.konusmaci == "ogrenci"]
    duygu.MockDuygu().cozumle(ses, ogr)
    gomme.MockGomme().kodla([b.metin for b in s.bolumler])
    ner.MockNer().bul([b.metin for b in s.bolumler])
    diarization.MockKonusmaciAyirici().gomme_cikar(ses[:16000])


def test_agir_kutuphane_ve_gpu_olmadan_calisir(tmp_path):
    """Ayrı süreçte: GPU gizli, model kütüphaneleri yüklenmez, model dosyası istenmez."""
    betik = r"""
import sys
sys.path.insert(0, sys.argv[1])
from app.ai import vad, diarization, stt, duygu, gomme, ner, hizalama, mock_veri
from app.ai.ortak import AdaptorAyari
m = AdaptorAyari(kip="mock")
g = mock_veri.gorusme_al("acil-1")
ses = mock_veri.demo_sesi(g)
v = vad.vad_olustur(m).bol(ses)
k = diarization.konusmaci_ayirici_olustur(m).ayir(ses, v.bolumler)
s = stt.stt_olustur(m).cevir(ses, v.bolumler)
d = hizalama.dokum_bolumleri(v, k, s, duraksama_olc=True)
gomme.gomme_olustur(m).kodla([x.metin for x in d])
ner.ner_olustur(m).bul([x.metin for x in d])
duygu.duygu_olustur(m).cozumle(ses, [duygu.AkustikBolum(x.baslangic, x.bitis, "ogrenci") for x in d if x.konusmaci == "ogrenci"])
agir = {"torch", "faster_whisper", "ctranslate2", "pyannote", "funasr", "silero_vad", "onnxruntime",
        "transformers", "sentence_transformers", "anthropic", "ollama", "httpx", "requests"}
print(",".join(sorted(agir & {a.split(".")[0] for a in sys.modules})))
"""
    ortam = {k: v for k, v in os.environ.items() if not k.endswith("_PROXY") and not k.endswith("_proxy")}
    ortam.update(CUDA_VISIBLE_DEVICES="", HF_HUB_OFFLINE="1", PYTHONIOENCODING="utf-8")
    sonuc = subprocess.run(
        [sys.executable, "-c", betik, str(API)], cwd=tmp_path, env=ortam, capture_output=True, text=True, timeout=120
    )
    assert sonuc.returncode == 0, sonuc.stderr
    assert sonuc.stdout.strip() == "", f"mock yolunda ağır kütüphane yüklendi: {sonuc.stdout}"


# --- 2. Belirlenimcilik ---


def test_mock_hat_belirlenimci(sesler):
    for ses in sesler.values():
        a, b = _hat(ses), _hat(ses.copy())
        assert a == b
        da = hizalama.dokum_bolumleri(*a, duraksama_olc=True)
        db_ = hizalama.dokum_bolumleri(*b, duraksama_olc=True)
        assert da == db_


def test_duygu_gomme_ner_belirlenimci(sesler):
    ses = sesler["kotulesen-1/3"]
    _, k, s = _hat(ses)
    ogr = [duygu.AkustikBolum(b.baslangic, b.bitis, "ogrenci", 10) for b in k.bolumler if b.konusmaci == "ogrenci"]
    assert [x.sozluge() for x in duygu.MockDuygu().cozumle(ses, ogr)] == [
        x.sozluge() for x in duygu.MockDuygu().cozumle(ses.copy(), ogr)
    ]
    metinler = [b.metin for b in s.bolumler]
    g1, g2 = gomme.MockGomme().kodla(metinler), gomme.MockGomme().kodla(list(metinler))
    assert np.array_equal(g1.vektorler, g2.vektorler) and g1.guven == g2.guven
    assert ner.MockNer().bul(metinler) == ner.MockNer().bul(metinler)
    k1 = diarization.MockKonusmaciAyirici().gomme_cikar(ses[:160000])
    k2 = diarization.MockKonusmaciAyirici().gomme_cikar(ses[:160000].copy())
    assert np.array_equal(k1.vektor, k2.vektor)


def test_gomme_surecler_arasi_ayni(tmp_path):
    """Python hash() tohumuna bağlı olmamalı (PYTHONHASHSEED farklı iki süreç)."""
    betik = (
        "import sys; sys.path.insert(0, sys.argv[1]); from app.ai.gomme import MockGomme;"
        "print(MockGomme().kodla(['Arkadaşlarım beni dışlıyor, sınıfta yalnızım.']).vektorler.tobytes().hex())"
    )
    cikti = []
    for tohum in ("1", "999"):
        ortam = {**os.environ, "PYTHONHASHSEED": tohum}
        r = subprocess.run([sys.executable, "-c", betik, str(API)], cwd=tmp_path, env=ortam, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        cikti.append(r.stdout)
    assert cikti[0] == cikti[1]


# --- Ses imzası ve senaryo çözme ---


@pytest.mark.parametrize("g", GORUSMELER, ids=GORUSME_ID)
def test_imza_senaryoyu_cozer(g, sesler):
    ses = sesler[f"{g.senaryo_id}/{g.gorusme_no}"]
    assert ses.dtype == np.float32 and ses.ndim == 1
    assert mock_veri.imza_coz(ses) == g.ses_kodu
    assert mock_veri.gorusme_coz(ses) is g


def test_imzasiz_ses_varsayilan_senaryo():
    ses = np.zeros(16000 * 5, dtype=np.float32)
    assert mock_veri.imza_coz(ses) is None
    assert (mock_veri.gorusme_coz(ses).senaryo_id, mock_veri.gorusme_coz(ses).gorusme_no) == mock_veri.VARSAYILAN_SENARYO


def test_ses_kodlari_benzersiz_ve_imza_araliginda():
    kodlar = [g.ses_kodu for g in GORUSMELER]
    assert len(kodlar) == len(set(kodlar))
    assert all(0 <= k < 64 for k in kodlar)
    with pytest.raises(ValueError):
        mock_veri.imza_uret(64)


def test_imza_gecikmeye_dayanikli(sesler):
    """Kodlayıcı gecikmesi: başa 50 ms sessizlik eklense de imza okunur."""
    ses = sesler["acil-2/1"]
    kaymis = np.concatenate([np.zeros(800, dtype=np.float32), ses])
    assert mock_veri.imza_coz(kaymis) == mock_veri.gorusme_al("acil-2").ses_kodu


@pytest.mark.parametrize(
    "ses",
    [
        np.zeros(16000, dtype=np.float64),
        np.zeros((2, 16000), dtype=np.float32),
        np.zeros(0, dtype=np.float32),
        np.array([0.0, np.nan], dtype=np.float32),
        [0.0] * 100,
    ],
    ids=["float64", "stereo", "bos", "nan", "liste"],
)
def test_ses_sozlesmesi_disi_girdi_reddedilir(ses):
    for adaptor in (vad.MockVad(), stt.MockStt()):
        with pytest.raises(SesBicimiHatasi):
            adaptor.bol(ses) if isinstance(adaptor, vad.MockVad) else adaptor.cevir(ses, ())
    with pytest.raises(SesBicimiHatasi):
        diarization.MockKonusmaciAyirici().ayir(ses, ())


# --- 3. Çıktı şekli (docs/04 3. ve 4. bölüm) ---


@pytest.mark.parametrize("g", GORUSMELER, ids=GORUSME_ID)
def test_vad_bolumleri(g, sesler):
    ses = sesler[f"{g.senaryo_id}/{g.gorusme_no}"]
    v = vad.MockVad().bol(ses)
    assert v.bolumler
    assert v.sure_sn == pytest.approx(ses.size / ortak.ORNEKLEME_HIZI, abs=1e-3)
    _sirali_ortusmesiz(((b.baslangic, b.bitis) for b in v.bolumler), v.sure_sn)
    assert v.bolumler[0].duraksama_oncesi_sn == 0
    for once, b in zip(v.bolumler, v.bolumler[1:]):
        assert 0 <= b.guven <= 1
        assert b.duraksama_oncesi_sn == pytest.approx(b.baslangic - once.bitis, abs=1e-3)
        assert b.duraksama_oncesi_sn >= 0


@pytest.mark.parametrize("g", GORUSMELER, ids=GORUSME_ID)
def test_konusmaci_bolumleri(g, sesler):
    ses = sesler[f"{g.senaryo_id}/{g.gorusme_no}"]
    v, k, _ = _hat(ses)
    assert k.yontem in ("pyannote", "rehber_ornegi", "iki_kume", "mock")
    _sirali_ortusmesiz(((b.baslangic, b.bitis) for b in k.bolumler), v.sure_sn)
    assert {b.konusmaci for b in k.bolumler} <= KONUSMACILAR
    assert {"rehber", "ogrenci"} <= {b.konusmaci for b in k.bolumler}
    assert all(0 <= b.guven <= 1 and b.kume for b in k.bolumler)
    # Aynı konuşmacı aynı kümede
    assert len({(b.konusmaci, b.kume) for b in k.bolumler}) == len({b.konusmaci for b in k.bolumler})


def test_rehber_kumesi_secimi():
    ses = mock_veri.demo_sesi(mock_veri.gorusme_al("olagan-1"))
    v, k, _ = _hat(ses)
    ogr_kume = next(b.kume for b in k.bolumler if b.konusmaci == "ogrenci")
    ters = diarization.rehber_kumesini_uygula(k, ogr_kume)
    assert not ters.rehber_secimi_gerekli
    for once, sonra in zip(k.bolumler, ters.bolumler):
        assert sonra.konusmaci == ("rehber" if once.kume == ogr_kume else "ogrenci")
    with pytest.raises(ValueError):
        diarization.rehber_kumesini_uygula(k, "YOK")


def test_konusmaci_gommesi_normlu():
    ses = mock_veri.demo_sesi(mock_veri.gorusme_al("olagan-1"))[: 10 * 16000]
    gm = diarization.MockKonusmaciAyirici().gomme_cikar(ses)
    assert gm.vektor.dtype == np.float32 and gm.vektor.ndim == 1
    assert np.linalg.norm(gm.vektor) == pytest.approx(1.0, abs=1e-5)
    assert 0 <= gm.guven <= 1
    assert "vektor" not in repr(gm)


@pytest.mark.parametrize("g", GORUSMELER, ids=GORUSME_ID)
def test_stt_bolumleri(g, sesler):
    ses = sesler[f"{g.senaryo_id}/{g.gorusme_no}"]
    v, _, s = _hat(ses)
    assert s.dil == "tr" and s.bolumler
    _sirali_ortusmesiz(((b.baslangic, b.bitis) for b in s.bolumler), v.sure_sn + 0.01)
    for b in s.bolumler:
        assert 0 <= b.stt_guven <= 1
        assert b.metin.strip()
        assert b.kelimeler
        _sirali_ortusmesiz((k.baslangic, k.bitis) for k in b.kelimeler)
        assert b.kelimeler[0].baslangic == b.baslangic and b.kelimeler[-1].bitis == b.bitis
        assert " ".join(k.metin for k in b.kelimeler) == b.metin
        assert all(0 <= k.guven <= 1 for k in b.kelimeler)


def test_stt_kirpilmis_seste_sinirda_kalir(sesler):
    ses = sesler["olagan-1/1"][: 30 * 16000]
    v, k, s = _hat(ses)
    assert max(b.bitis for b in s.bolumler) <= 30.0 + 1e-6
    assert max(b.bitis for b in v.bolumler) <= 30.0 + 1e-6
    assert max(b.bitis for b in k.bolumler) <= 30.0 + 1e-6


def test_guven_hesapla_sinirli():
    assert stt.guven_hesapla(0.0) == 1.0
    assert stt.guven_hesapla(0.5) == 1.0
    assert 0 < stt.guven_hesapla(-3.0) < 1
    assert stt.guven_hesapla(-1.0) == pytest.approx(math.exp(-1.0))


def test_ham_metin_repr_ile_sizmaz(sesler):
    """Döküm metni log ve hata iletisine repr ile düşmemeli (ADR-045)."""
    ses = sesler["acil-1/1"]
    v, k, s = _hat(ses)
    d = hizalama.dokum_bolumleri(v, k, s, duraksama_olc=True)
    gizli = "yaşamak"
    assert any(gizli in b.metin for b in s.bolumler)
    for nesne in (s, *s.bolumler, *s.bolumler[0].kelimeler, *d, mock_veri.gorusme_al("acil-1")):
        assert gizli not in repr(nesne)
        assert "Nilsu" not in repr(nesne)
    varliklar = ner.MockNer().bul(["Hoş geldin Nilsu."])
    assert "Nilsu" not in repr(varliklar)


@pytest.mark.parametrize("g", GORUSMELER, ids=GORUSME_ID)
def test_duygu_olasiliklari(g, sesler):
    ses = sesler[f"{g.senaryo_id}/{g.gorusme_no}"]
    _, k, s = _hat(ses)
    ogr = [b for b in k.bolumler if b.konusmaci == "ogrenci"]
    girdi = [duygu.AkustikBolum(b.baslangic, b.bitis, "ogrenci") for b in ogr]
    sonuc = duygu.MockDuygu().cozumle(ses, girdi)
    assert len(sonuc) == len(girdi)
    for b, x in zip(girdi, sonuc):
        assert (x.baslangic, x.bitis) == (b.baslangic, b.bitis)
        assert tuple(x.olasiliklar) == duygu.DUYGU_SINIFLARI
        assert sum(x.olasiliklar.values()) == pytest.approx(1.0, abs=0.01)
        assert all(0 <= p <= 1 for p in x.olasiliklar.values())
        assert 0 <= x.guven <= 1
        assert x.guven == pytest.approx(max(x.olasiliklar.values()))
        assert x.perde_hz is None or 60 < x.perde_hz < 600
        assert x.enerji_db <= 0
        assert x.model_surumu
        assert set(x.sozluge()) == {
            "baslangic", "bitis", "olasiliklar", "guven", "perde_hz", "hiz_hece_sn", "enerji_db", "model_surumu"
        }


@pytest.mark.parametrize("konusmaci", ["rehber", "bilinmiyor"])
def test_duygu_yalniz_ogrenci_bolumunde(konusmaci, sesler):
    """ADR-033 ve M7: rehber ve 'bilinmiyor' bölümleri akustik analize girmez."""
    ses = sesler["olagan-1/1"]
    with pytest.raises(ValueError):
        duygu.MockDuygu().cozumle(ses, [duygu.AkustikBolum(2.0, 5.0, konusmaci)])
    with pytest.raises(ValueError):
        duygu.MockDuygu().cozumle(
            ses, [duygu.AkustikBolum(10.0, 12.0, "ogrenci"), duygu.AkustikBolum(2.0, 5.0, konusmaci)]
        )


def test_duygu_ters_bolum_reddedilir(sesler):
    with pytest.raises(ValueError):
        duygu.MockDuygu().cozumle(sesler["olagan-1/1"], [duygu.AkustikBolum(5.0, 5.0, "ogrenci")])


def test_duygu_karsiliksiz_bolum_dusuk_guven(sesler):
    """Senaryoda karşılığı olmayan (ör. rehber bölümü elle öğrenciye çevrilmiş) yer: düz dağılım, düşük güven."""
    ses = sesler["olagan-1/1"]
    _, k, _ = _hat(ses)
    rehber = next(b for b in k.bolumler if b.konusmaci == "rehber")
    x = duygu.MockDuygu().cozumle(ses, [duygu.AkustikBolum(rehber.baslangic, rehber.bitis, "ogrenci")])[0]
    assert sum(x.olasiliklar.values()) == pytest.approx(1.0)
    assert x.guven == pytest.approx(1 / len(duygu.DUYGU_SINIFLARI))
    assert x.perde_hz is None


def test_hece_say():
    assert duygu.hece_say("merhaba") == 3
    assert duygu.hece_say("[AKRAN_1] geldi") == 4
    assert duygu.hece_say("") == 0


@pytest.mark.parametrize("g", GORUSMELER, ids=GORUSME_ID)
def test_hizalama_dokum(g, sesler):
    ses = sesler[f"{g.senaryo_id}/{g.gorusme_no}"]
    v, k, s = _hat(ses)
    d = hizalama.dokum_bolumleri(v, k, s, duraksama_olc=True, notr_acilis_bitis_sn=g.notr_acilis_bitis_sn)
    assert [b.sira for b in d] == list(range(len(d)))
    _sirali_ortusmesiz(((b.baslangic, b.bitis) for b in d), v.sure_sn + 0.01)
    for b in d:
        assert b.konusmaci in KONUSMACILAR
        assert 0 <= b.konusmaci_guven <= 1 and 0 <= b.stt_guven <= 1
        assert b.duraksama_oncesi_sn is not None and b.duraksama_oncesi_sn >= 0
        if b.konusmaci_guven < hizalama.KONUSMACI_GUVEN_ESIGI:
            assert b.konusmaci == "bilinmiyor"
    assert any(b.notr_acilis for b in d) and not all(b.notr_acilis for b in d)
    # Bütün replik metni dökümde (acil kural hepsini görmeli)
    beklenen = " ".join(r.metin for r in g.replikalar).split()
    assert " ".join(b.metin for b in d).split() == beklenen
    # Konuşmacılar senaryoyla aynı
    for b in d:
        if b.metin:
            orta = (b.baslangic + b.bitis) / 2
            r = next(r for r in g.replikalar if r.baslangic <= orta <= r.bitis)
            beklenen_k = r.konusmaci if r.konusmaci_guven >= hizalama.KONUSMACI_GUVEN_ESIGI else "bilinmiyor"
            assert b.konusmaci == beklenen_k


def test_hizalama_rizasiz_duraksama_yok(sesler):
    """ADR-045: akustik rıza yoksa duraksama ölçülmez."""
    d = hizalama.dokum_bolumleri(*_hat(sesler["olagan-1/1"]), duraksama_olc=False)
    assert d and all(b.duraksama_oncesi_sn is None for b in d)


def test_hizalama_dusuk_konusmaci_guveni_bilinmiyor(sesler):
    d = hizalama.dokum_bolumleri(*_hat(sesler["olagan-1/1"]), duraksama_olc=True, konusmaci_guven_esigi=1.01)
    assert {b.konusmaci for b in d} == {"bilinmiyor"}


def test_hizalama_vad_disi_metin_atilmaz_guveni_duser():
    v = vad.VadSonucu(vad.bolum_yap([(0.0, 2.0, 0.9)]), 10.0, "t")
    k = diarization.KonusmaciSonucu(
        (diarization.KonusmaciBolumu(0.0, 10.0, "ogrenci", 0.9, "K1"),), "mock", False, "t"
    )
    s = stt.SttSonucu(
        (
            stt.SttBolumu(0.5, 1.5, "birinci", 0.9),
            stt.SttBolumu(5.0, 6.0, "ikinci", 0.9),
        ),
        "tr",
        "t",
    )
    d = hizalama.dokum_bolumleri(v, k, s, duraksama_olc=True)
    assert [b.metin for b in d] == ["birinci", "ikinci"]
    assert d[0].stt_guven == 0.9
    assert d[1].stt_guven <= hizalama.VAD_DISI_GUVEN_TAVANI


def test_hizalama_cevrilmeyen_konusma_bos_bolum_olur():
    """M8: VAD konuşma dedi, STT metin vermedi -> boş metin, 0 güven (manuel doğrulama)."""
    v = vad.VadSonucu(vad.bolum_yap([(0.0, 2.0, 0.9), (4.0, 7.0, 0.9)]), 10.0, "t")
    k = diarization.KonusmaciSonucu(
        (diarization.KonusmaciBolumu(0.0, 10.0, "ogrenci", 0.9, "K1"),), "mock", False, "t"
    )
    s = stt.SttSonucu((stt.SttBolumu(0.2, 1.8, "merhaba hocam", 0.8),), "tr", "t")
    d = hizalama.dokum_bolumleri(v, k, s, duraksama_olc=True)
    bos = [b for b in d if not b.metin]
    assert len(bos) == 1 and bos[0].stt_guven == 0.0 and (bos[0].baslangic, bos[0].bitis) == (4.0, 7.0)
    assert bos[0].duraksama_oncesi_sn == pytest.approx(2.0)


def test_gomme_sekli():
    metinler = ["Arkadaşlarım beni dışlıyor, sınıfta yalnızım.", "Sınav kaygım var, üniversite kazanamam.", "evet"]
    g = gomme.MockGomme().kodla(metinler)
    assert g.vektorler.dtype == np.float32 and g.vektorler.shape[0] == 3
    assert np.allclose(np.linalg.norm(g.vektorler, axis=1), 1.0, atol=1e-5)
    assert all(0 <= x <= 1 for x in g.guven)
    assert g.guven[2] < g.guven[0]
    sorgu = gomme.MockGomme().kodla(["arkadaş dışlanma yalnız", "sınav gelecek üniversite"], tur="sorgu").vektorler
    benzerlik = g.vektorler[:2] @ sorgu.T
    assert benzerlik[0, 0] > benzerlik[0, 1] and benzerlik[1, 1] > benzerlik[1, 0]


def test_gomme_bos_liste():
    g = gomme.MockGomme().kodla([])
    assert g.vektorler.shape[0] == 0 and g.vektorler.ndim == 2 and g.guven == ()


def test_gomme_bos_metin_nan_uretmez():
    g = gomme.MockGomme().kodla(["", "...", "   "])
    assert np.isfinite(g.vektorler).all()


def test_ner_senaryo_adlarini_bulur():
    adlar = mock_veri.varlik_sozlugu()
    n = ner.MockNer()
    metin = "Dün Doruk Efe'yle Çamlıgeçit'e gittik, Berfu'ya da söyledim."
    (bulunan,) = n.bul([metin]).varliklar
    _sirali_ortusmesiz((v.baslangic, v.bitis) for v in bulunan)
    sonuc = {metin[v.baslangic : v.bitis]: v.tur for v in bulunan}
    assert sonuc == {"Doruk Efe": "KISI", "Çamlıgeçit": "MEKAN", "Berfu": "KISI"}
    assert all(v.metin == metin[v.baslangic : v.bitis] and 0 <= v.guven <= 1 for v in bulunan)
    assert all(t in ("KISI", "MEKAN", "KURUM", "TARIH") for t in adlar.values())


@pytest.mark.parametrize("g", GORUSMELER, ids=GORUSME_ID)
def test_ner_senaryodaki_butun_uydurma_adlar_yakalanir(g):
    """Maskeleme için: senaryoda geçen her uydurma ad, geçtiği replikte bulunur."""
    adlar = mock_veri.varlik_sozlugu()
    metinler = [r.metin for r in g.replikalar]
    sonuc = ner.MockNer().bul(metinler).varliklar
    assert len(sonuc) == len(metinler)
    for metin, varliklar in zip(metinler, sonuc):
        _sirali_ortusmesiz((v.baslangic, v.bitis) for v in varliklar)
        kapsanan = [metin[v.baslangic : v.bitis] for v in varliklar]
        for ad in adlar:
            if ad in metin:
                assert ad in kapsanan, (g.senaryo_id, ad)
