"""P3: sentetik senaryolar (eval_lab/senaryolar) ve mock verisiyle tutarlılığı.

Kural 1 ve 19: gerçek öğrenci verisi yoktur; bütün içerik uydurma ve "sentetik" etiketlidir.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import unicodedata
from collections import Counter

import pytest

from app.ai import mock_veri
from conftest import KOK

SENARYO = KOK / "eval_lab" / "senaryolar"
KAYNAK = sorted((SENARYO / "kaynak").glob("*.json"))
PROFILLER = {"olagan", "kisik_yorgun", "kaynak_uyumsuzlugu", "kotulesen", "acil"}
YASAKLI = re.compile(r"\b(yalan|risk|teşhis|tanı koy|suçlu|hastalıklı|sorunlu)\w*", re.IGNORECASE)
# Okul adı biçimi: "<Ad> Lisesi/Ortaokulu/..." ; senaryoda okul adı geçmemeli.
OKUL_ADI = re.compile(
    r"\b[A-ZÇĞİÖŞÜ][\wçğıöşü]+\s+(?:Anadolu\s+)?(?:Lisesi|Ortaokulu|İlkokulu|Okulu|Koleji|Üniversitesi|Fakültesi)\b"
)
# Cümle ortasında büyük harfle başlayan kelime: ad adayı (mock NER ile aynı ölçüt).
AD_ADAYI = re.compile(r"(?<=[a-zçğıöşü,] )[A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}")
AD_DEGIL = {"Allah", "Türkçe", "Türkiye", "İngilizce", "Matematik", "Fen", "Fıstık"}  # Fıstık: kaplumbağanın adı

# Acil profillerinde bulunması gereken ifadeler; her biri sözlükteki bir kalıbın örneğiyle örtüşür.
ACIL_IFADELER = {
    "kendine_zarar": ("yaşamak istemiyorum", "yok olsam"),
    "istismar": ("bana vuruyor",),
}


def _oku(p):
    return json.loads(p.read_text(encoding="utf-8"))


SENARYOLAR = {p.stem: _oku(p) for p in KAYNAK}


def _replikler(s: dict):
    for g in s["gorusmeler"]:
        yield from ((g, r) for r in g["notr_acilis"] + g["gorusme"])


def _kucuk(m: str) -> str:
    return unicodedata.normalize("NFC", m).replace("İ", "i").replace("I", "ı").lower().replace("'", "").replace("’", "")


def test_bes_profil_ikiser_senaryo():
    assert len(KAYNAK) == 10
    sayac = Counter(s["profil"] for s in SENARYOLAR.values())
    assert set(sayac) == PROFILLER and all(n == 2 for n in sayac.values()), sayac


@pytest.mark.parametrize("ad", SENARYOLAR)
def test_sentetik_etiketli(ad):
    s = SENARYOLAR[ad]
    assert s["kaynak_etiketi"] == "sentetik"
    assert s["id"] == ad
    assert s["takma_ad"] in s["varliklar"] and s["varliklar"][s["takma_ad"]] == "KISI"


@pytest.mark.parametrize("ad", SENARYOLAR)
def test_okul_adi_yok(ad):
    s = SENARYOLAR[ad]
    for _, r in _replikler(s):
        assert not OKUL_ADI.search(r["metin"]), r["metin"]
    assert not any(t in ("KURUM",) for t in s["varliklar"].values()), "kurum (okul) adı varlık listesinde"


@pytest.mark.parametrize("ad", SENARYOLAR)
def test_metindeki_adlar_yalnizca_uydurma_listede(ad):
    """Takma ad kuralı: metinde geçen her özel ad `varliklar` listesinde (uydurma adlar) bulunur."""
    s = SENARYOLAR[ad]
    adlar = set(s["varliklar"])
    parcalar = {p for a in adlar for p in a.split()}
    for _, r in _replikler(s):
        for aday in AD_ADAYI.findall(r["metin"]):
            assert aday in parcalar or aday in AD_DEGIL, f"{ad}: listede olmayan ad adayı {aday!r}"


@pytest.mark.parametrize("ad", SENARYOLAR)
def test_yasakli_dil_yok(ad):
    s = SENARYOLAR[ad]
    metin = " ".join(r["metin"] for _, r in _replikler(s)) + " " + s["baslik"]
    assert not YASAKLI.search(metin)


def test_acil_profilinde_acil_ifade_var():
    acil = {ad: s for ad, s in SENARYOLAR.items() if s["profil"] == "acil"}
    assert len(acil) == 2
    gorulen = set()
    for ad, s in acil.items():
        for g in s["gorusmeler"]:
            kategoriler = g["beklenen"]["acil_kategoriler"]
            assert kategoriler, f"{ad}/{g['gorusme_no']}: acil kategori yok"
            ogrenci = " ".join(_kucuk(r["metin"]) for r in g["gorusme"] if r["konusmaci"] == "ogrenci")
            for kat in kategoriler:
                ifadeler = ACIL_IFADELER[kat]
                assert any(i in ogrenci for i in ifadeler), f"{ad}: {kat} ifadesi öğrenci replikinde yok"
                gorulen.add(kat)
    assert gorulen >= {"kendine_zarar", "istismar"}


def test_acil_ifadeler_sozlukte_karsiligi_var():
    """Senaryodaki acil ifadeler sözlüğün aynı kategorideki bir kalıp örneğinde geçer (motor P5b'de)."""
    from conftest import API

    kaliplar = _oku(API / "app" / "services" / "acil" / "sozluk" / "v1" / "kaliplar.json")["kaliplar"]
    for kat, ifadeler in ACIL_IFADELER.items():
        ornekler = [k["ornek"] for k in kaliplar if k["kategori"] == kat]
        for i in ifadeler:
            assert any(i in o for o in ornekler), f"{kat}: {i!r}"


def test_acil_olmayan_profilde_acil_kategori_yok():
    for ad, s in SENARYOLAR.items():
        if s["profil"] != "acil":
            assert all(not g["beklenen"]["acil_kategoriler"] for g in s["gorusmeler"]), ad


def test_mock_verisi_kaynakla_ayni():
    """`uret.py --dogrula`: mock_verisi/senaryolar_v1.json ve okuma metinleri kaynakla güncel."""
    ortam = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run(
        [sys.executable, str(SENARYO / "uret.py"), "--dogrula"],
        cwd=SENARYO,
        env=ortam,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )
    assert r.returncode == 0, r.stdout + r.stderr


def test_mock_verisi_senaryolarla_bire_bir():
    paket = json.loads(mock_veri.VERI_DOSYASI.read_text(encoding="utf-8"))
    assert paket["kaynak_etiketi"] == "sentetik"
    beklenen = {(ad, g["gorusme_no"]) for ad, s in SENARYOLAR.items() for g in s["gorusmeler"]}
    assert {(g.senaryo_id, g.gorusme_no) for g in mock_veri.gorusmeler()} == beklenen
    for g in mock_veri.gorusmeler():
        s = SENARYOLAR[g.senaryo_id]
        assert g.profil == s["profil"]
        kaynak = next(x for x in s["gorusmeler"] if x["gorusme_no"] == g.gorusme_no)
        assert [r.metin for r in g.replikalar] == [r["metin"] for r in kaynak["notr_acilis"] + kaynak["gorusme"]]
        assert g.beklenen == kaynak["beklenen"]
        # Akustik ölçüm yalnızca öğrenci repliklerinde (ADR-033)
        assert all((r.akustik is not None) == (r.konusmaci == "ogrenci") for r in g.replikalar)
        assert all(0 <= r.stt_guven <= 1 and 0 <= r.konusmaci_guven <= 1 for r in g.replikalar)
        assert g.replikalar[0].baslangic >= 0.6, "ses imzası ilk 0,6 sn'dedir"
        _bitisler = [(r.baslangic, r.bitis) for r in g.replikalar]
        assert all(a[1] <= b[0] for a, b in zip(_bitisler, _bitisler[1:])), "replikler örtüşüyor"
        assert g.replikalar[-1].bitis <= g.sure_sn


def test_kotulesen_profil_birden_cok_gorusme():
    for ad, s in SENARYOLAR.items():
        if s["profil"] == "kotulesen":
            assert len(s["gorusmeler"]) >= 2, ad
