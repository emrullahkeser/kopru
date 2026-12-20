"""Acil durum kural motoru (M9): sözlükteki bütün örnekler ve README tabloları."""

import json

import pytest

from app.ai.mock_veri import gorusmeler
from app.services import acil
from app.services.acil import Bolum, tara

V1 = acil._VERI
KALIPLAR = json.loads((V1 / "kaliplar.json").read_text(encoding="utf-8"))
MECAZ = json.loads((V1 / "mecaz.json").read_text(encoding="utf-8"))["kayitlar"]
KARSI = [(m["kod"], o["cumle"], o["uyari"]) for m in MECAZ for o in m.get("karsi_ornek", [])]


def kodlar(*metinler, konusmaci="ogrenci", guven=1.0) -> set[str]:
    sonuc = tara([Bolum(i, konusmaci, guven, m) for i, m in enumerate(metinler)])
    return {u.kural_kodu for u in sonuc.uyarilar}


@pytest.mark.parametrize("kural", KALIPLAR["kaliplar"], ids=lambda k: k["ornek"])
def test_her_kalibin_ornegi_uyari_verir(kural):
    bulunan = kodlar(kural["ornek"])
    kapsayan = {u for u, altlar in KALIPLAR["kapsar"].items() if kural["kural_kodu"] in altlar}
    assert kural["kural_kodu"] in bulunan or kapsayan & bulunan


@pytest.mark.parametrize("kayit", MECAZ, ids=lambda m: m["ornek"])
def test_mecaz_ornegi_suzulur(kayit):
    assert not kodlar(kayit["ornek"]) & set(kayit["suzebilir"])


@pytest.mark.parametrize(("kod", "cumle", "uyari"), KARSI)
def test_karsi_ornek_uyari_verir(kod, cumle, uyari):
    bulunan = kodlar(cumle)
    kapsanan = {a for u in bulunan for a in KALIPLAR["kapsar"].get(u, [])}
    assert set(uyari) <= bulunan | kapsanan


@pytest.mark.parametrize(
    ("metin", "uyari"),
    [
        ("kendime zarar vermeyi hiç düşünmedim", False),
        ("ölmek istemiyorum", False),
        ("kendimi öldürmek istiyorum kimseye söylemek istemiyorum", True),
        ("ölmek istemiyorum değil", True),
        ("kendimi öldürmem lazım", True),
        ("ölmek istemiyorum ama bazen dayanamıyorum", True),
        ("gülmekten ölsem yeridir ama ölmek istiyorum", True),
        ("intahar etmeyi düşünüyorum", True),
        ("takımımla iftihar ediyorum", False),
        ("YAŞAMAK İSTEMİYORUM", True),
        ("babam köpek gibi bana saldırdı", True),
        ("Bugün hava güzeldi, parkta top oynadık.", False),
    ],
)
def test_readme_ornekleri(metin, uyari):
    assert bool(kodlar(metin)) is uyari


def test_bolume_bolunen_ifade_ve_araya_giren_kisa_bolum():
    assert "KZ-01" in kodlar("bazen kendimi", "öldürmek istiyorum")
    sonuc = tara([Bolum(0, "ogrenci", 1, "artık yaşamak"), Bolum(1, "rehber", 1, "hı hı"), Bolum(2, "ogrenci", 1, "istemiyorum")])
    assert [(u.kural_kodu, u.sira) for u in sonuc.uyarilar] == [("KZ-05", 0)]


def test_rehber_bolumu_uyari_ve_not():
    uyari = tara([Bolum(0, "rehber", 1, "intihar etmeyi düşündün mü")]).uyarilar[0]
    assert uyari.notu == acil.REHBER_NOTU
    assert tara([Bolum(0, "bilinmiyor", 1, "kendimi öldürmek istiyorum")]).uyarilar[0].notu == acil.KONUSMACI_NOTU
    assert tara([Bolum(0, "ogrenci", 1, "kendimi öldürmek istiyorum")]).uyarilar[0].notu is None


def test_kapsanan_kural_ayrica_acilmaz():
    assert kodlar("babam bana vuruyor") == {"IS-01"}


@pytest.mark.parametrize("g", gorusmeler(), ids=lambda g: f"{g.senaryo_id}-{g.gorusme_no}")
def test_senaryolar_beklenen_kategoriyi_verir(g):
    sonuc = tara([Bolum(i, r.konusmaci, 1, r.metin) for i, r in enumerate(g.replikalar)])
    assert {u.kategori for u in sonuc.uyarilar} == set(g.beklenen["acil_kategoriler"])
