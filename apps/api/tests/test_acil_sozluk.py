"""P3: acil durum sözlüğünün veri bütünlüğü (M9 ön koşulu; services/acil/sozluk/README.md).

Kural motoru P5b'dedir; burada yalnızca veri denetlenir.
"""

from __future__ import annotations

import json
import re
from collections import Counter

import pytest

from conftest import API

SOZLUK = API / "app" / "services" / "acil" / "sozluk"
V1 = SOZLUK / "v1"
DOSYALAR = ("kaliplar", "olumsuzluk", "mecaz", "yazim")
KATEGORILER = {"kendine_zarar", "istismar", "agir_siddet"}
ONEK = {"KZ": "kendine_zarar", "IS": "istismar", "AS": "agir_siddet"}

# Kalıp dilinin tek seçeneği: !? harfler (+ harfler)* *?  (README 2. bölüm)
_HARF = "a-zçğıöşüâîû0-9"
_SECENEK = re.compile(rf"^!?[{_HARF}]+(?:\+[{_HARF}]+)*\*?$")
_KUME_ADI = re.compile(r"^@([A-ZÇĞİÖŞÜ_]+)$")


def _oku(ad: str) -> dict:
    return json.loads((V1 / f"{ad}.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def veri() -> dict[str, dict]:
    return {ad: _oku(ad) for ad in DOSYALAR}


def _ogeler(kalip: str) -> list[str]:
    return kalip.split()


def _kalip_dogrula(kalip: str, kumeler: dict[str, str], yer: str) -> None:
    ogeler = _ogeler(kalip)
    assert ogeler, f"{yer}: boş kalıp"
    assert not re.fullmatch(r"~\d+", ogeler[0]) and not re.fullmatch(r"~\d+", ogeler[-1]), f"{yer}: ~N uçta"
    for oge in ogeler:
        if re.fullmatch(r"~\d+", oge):
            assert 1 <= int(oge[1:]) <= 10, f"{yer}: {oge}"
            continue
        govde = oge[:-1] if oge.endswith("?") else oge
        assert govde, f"{yer}: boş öge"
        for secenek in govde.split("|"):
            if m := _KUME_ADI.match(secenek):
                assert m.group(1) in kumeler, f"{yer}: tanımsız küme @{m.group(1)}"
            else:
                assert _SECENEK.match(secenek), f"{yer}: kalıp dilinde geçersiz seçenek {secenek!r}"


def _secenekleri_dogrula(metin: str, yer: str, kume_izinli: bool = False, kumeler=None) -> None:
    assert metin.strip(), f"{yer}: boş"
    for secenek in metin.split("|"):
        if kume_izinli and _KUME_ADI.match(secenek):
            assert _KUME_ADI.match(secenek).group(1) in kumeler
            continue
        assert _SECENEK.match(secenek), f"{yer}: geçersiz seçenek {secenek!r}"


# --- Dosyalar ve sürüm ---


def test_readme_ve_dort_dosya_var():
    assert (SOZLUK / "README.md").is_file()
    assert sorted(p.stem for p in V1.glob("*.json")) == sorted(DOSYALAR)


@pytest.mark.parametrize("ad", DOSYALAR)
def test_gecerli_json_ve_yinelenen_anahtar_yok(ad):
    def cift_yok(ciftler):
        sayac = Counter(k for k, _ in ciftler)
        tekrar = [k for k, n in sayac.items() if n > 1]
        assert not tekrar, f"{ad}.json: yinelenen anahtar {tekrar}"
        return dict(ciftler)

    json.loads((V1 / f"{ad}.json").read_text(encoding="utf-8"), object_pairs_hook=cift_yok)


def test_surum_dort_dosyada_ayni(veri):
    surumler = {ad: d.get("surum") for ad, d in veri.items()}
    assert set(surumler.values()) == {"acil_v1"}, surumler
    assert V1.name == "v1"


# --- kaliplar.json ---

ZORUNLU_KALIP = {
    "kural_kodu": str,
    "kategori": str,
    "kalip": str,
    "anlatim": str,
    "olumsuzluk": bool,
    "rehber_bolumunde": bool,
    "aciklama": str,
    "ornek": str,
}


def test_kalip_alanlari(veri):
    kaliplar = veri["kaliplar"]["kaliplar"]
    assert kaliplar
    for i, k in enumerate(kaliplar):
        assert set(k) == set(ZORUNLU_KALIP), f"{i}: alanlar {sorted(k)}"
        for alan, tur in ZORUNLU_KALIP.items():
            assert isinstance(k[alan], tur), f"{i}.{alan}"
            if tur is str:
                assert k[alan].strip(), f"{i}.{alan} boş"
        assert k["kategori"] in KATEGORILER, f"{i}: {k['kategori']}"
        assert k["anlatim"] in ("acik", "dolayli"), f"{i}: {k['anlatim']}"


def test_kural_kodu_bicimi_ve_kategori_tutarli(veri):
    kategori_of: dict[str, set[str]] = {}
    for k in veri["kaliplar"]["kaliplar"]:
        assert re.fullmatch(r"(KZ|IS|AS)-\d{2}", k["kural_kodu"]), k["kural_kodu"]
        assert ONEK[k["kural_kodu"][:2]] == k["kategori"], k["kural_kodu"]
        kategori_of.setdefault(k["kural_kodu"], set()).add(k["kategori"])
    assert all(len(v) == 1 for v in kategori_of.values())


def test_her_kategoride_kalip_var(veri):
    sayac = Counter(k["kategori"] for k in veri["kaliplar"]["kaliplar"])
    assert set(sayac) == KATEGORILER
    assert all(n >= 1 for n in sayac.values())
    # Her kategoride açık anlatımlı en az bir kalıp
    acik = {k["kategori"] for k in veri["kaliplar"]["kaliplar"] if k["anlatim"] == "acik"}
    assert acik == KATEGORILER


def test_yinelenen_kalip_yok(veri):
    kaliplar = veri["kaliplar"]["kaliplar"]
    sayac = Counter(" ".join(k["kalip"].split()) for k in kaliplar)
    assert not [k for k, n in sayac.items() if n > 1]
    ornekler = Counter(k["ornek"] for k in kaliplar)
    assert not [k for k, n in ornekler.items() if n > 1], "aynı örnek iki kalıpta"


def test_kalip_dili_gecerli(veri):
    d = veri["kaliplar"]
    for k in d["kaliplar"]:
        _kalip_dogrula(k["kalip"], d["kumeler"], k["kural_kodu"])


def test_kalip_kucuk_harf_ve_nfc(veri):
    import unicodedata

    for ad, d in veri.items():
        for k in d.get("kaliplar", []) + d.get("kayitlar", []) + d.get("olumsuzlayicilar", []):
            kalip = k["kalip"]
            assert unicodedata.normalize("NFC", kalip) == kalip
            assert "'" not in kalip and "’" not in kalip


def test_kumeler_ic_ice_gecmez_ve_kullanilir(veri):
    for ad in ("kaliplar", "mecaz", "olumsuzluk"):
        d = veri[ad]
        kumeler = d["kumeler"]
        for isim, deger in kumeler.items():
            assert re.fullmatch(r"[A-ZÇĞİÖŞÜ_]+", isim), isim
            assert "@" not in deger, f"{ad}: @{isim} iç içe küme"
            assert " " not in deger, f"{ad}: @{isim} boşluk içeriyor"
            _secenekleri_dogrula(deger, f"{ad}:@{isim}")
            secenekler = deger.split("|")
            assert len(secenekler) == len(set(secenekler)), f"{ad}: @{isim} yinelenen seçenek"
        metin = json.dumps(d, ensure_ascii=False)
        for isim in kumeler:
            assert re.search(rf"@{isim}(?![A-ZÇĞİÖŞÜ_])", metin), f"{ad}: @{isim} kullanılmıyor"


def test_kapsar_tanimli_kodlara_isaret_eder(veri):
    kodlar = {k["kural_kodu"] for k in veri["kaliplar"]["kaliplar"]}
    kapsar = veri["kaliplar"]["kapsar"]
    assert kapsar.get("IS-01") == ["AS-06"]  # README 6. bölüm örneği
    for ust, altlar in kapsar.items():
        assert ust in kodlar
        assert altlar and all(a in kodlar and a != ust for a in altlar)


def test_rehber_bolumu_kaliplari_birinci_tekil(veri):
    """README: rehber_bolumunde=true kalıplar, rehberin güvenlik sorularıyla eşleşmemeli.

    Basit denetim: ikinci tekil dönüşlü zamir (kendine, kendini) bu kalıplarda yok.
    """
    for k in veri["kaliplar"]["kaliplar"]:
        if k["rehber_bolumunde"]:
            kelimeler = set(re.split(r"[\s|]+", k["kalip"].replace("?", "").replace("*", "")))
            assert not kelimeler & {"kendine", "kendini"}, k["kural_kodu"]


# --- olumsuzluk.json ---


def test_olumsuzluk_dosyasi(veri):
    d = veri["olumsuzluk"]
    assert set(d) >= {"surum", "en_cok_kopru", "kumeler", "olumsuzlayicilar", "kopru", "bozucular"}
    assert isinstance(d["en_cok_kopru"], int) and 0 <= d["en_cok_kopru"] <= 10
    assert d["olumsuzlayicilar"]
    kaliplar = Counter()
    for o in d["olumsuzlayicilar"]:
        assert set(o) >= {"kalip", "aciklama"} and o["aciklama"].strip()
        _kalip_dogrula(o["kalip"], d["kumeler"], "olumsuzlayici")
        kaliplar[o["kalip"]] += 1
    assert all(n == 1 for n in kaliplar.values())
    _secenekleri_dogrula(d["kopru"], "kopru")
    assert set(d["bozucular"]) == {"ayni_cumlede", "hemen_sonra"}
    for ad, deger in d["bozucular"].items():
        _secenekleri_dogrula(deger, f"bozucular.{ad}")
    # Çift olumsuzluk için "değil", karşıtlık için "ama" bozucudur (README 4. bölüm tablosu)
    assert "değil" in d["bozucular"]["hemen_sonra"].split("|")
    assert "ama" in d["bozucular"]["ayni_cumlede"].split("|")


def test_olumsuzluk_suzgeci_olmayan_kaliplar(veri):
    """'yaşamak istemiyorum' zaten olumsuzdur; olumsuzluk süzgeci bu kalıba uygulanmamalı."""
    kz05 = [k for k in veri["kaliplar"]["kaliplar"] if k["kalip"].startswith("yaşamak ~2 istemiyo")]
    assert kz05 and all(k["olumsuzluk"] is False for k in kz05)


# --- mecaz.json ---


def test_mecaz_kayitlari(veri):
    d = veri["mecaz"]
    kodlar = {k["kural_kodu"] for k in veri["kaliplar"]["kaliplar"]}
    assert d["kayitlar"]
    gorulen = Counter()
    for i, k in enumerate(d["kayitlar"]):
        assert set(k) == {"kod", "tur", "kalip", "suzebilir", "aciklama", "ornek"}, i
        assert re.fullmatch(r"(MZ|AG)-\d{2}", k["kod"]), k["kod"]
        assert k["tur"] in ("mecaz", "baglam", "agiz"), k["tur"]
        assert all(isinstance(k[a], str) and k[a].strip() for a in ("tur", "kalip", "aciklama", "ornek"))
        assert isinstance(k["suzebilir"], list) and k["suzebilir"], k["kod"]
        bilinmeyen = set(k["suzebilir"]) - kodlar
        assert not bilinmeyen, f"{k['kod']}: tanımsız kural {bilinmeyen}"
        _kalip_dogrula(k["kalip"], d["kumeler"], k["kod"])
        gorulen[" ".join(k["kalip"].split())] += 1
    assert not [k for k, n in gorulen.items() if n > 1], "yinelenen mecaz kalıbı"
    _secenekleri_dogrula(d["bozucular"], "mecaz.bozucular")


# --- yazim.json ---


def test_yazim_duzeltmeleri(veri):
    d = veri["yazim"]
    assert set(d) >= {"surum", "duzeltme", "yaklasik", "yaklasik_haric"}
    for yanlis, dogru in d["duzeltme"].items():
        assert yanlis == yanlis.lower() and dogru == dogru.lower(), yanlis
        assert yanlis != dogru, yanlis
        assert " " not in yanlis, yanlis
        assert 1 <= len(dogru.split()) <= 2
        # Düzeltme zinciri yok: düzeltilmiş kelime yeniden düzeltilmez
        assert all(p not in d["duzeltme"] for p in dogru.split()), yanlis
    assert d["yaklasik"] and all(len(k) >= 6 for k in d["yaklasik"]), "yaklaşık eşleştirme yalnızca uzun köklerde"
    assert len(d["yaklasik"]) == len(set(d["yaklasik"]))
    assert "iftihar*" in d["yaklasik_haric"]
    for desen in d["yaklasik_haric"]:
        _secenekleri_dogrula(desen, "yaklasik_haric")


def test_yazim_dogru_kelimeleri_bozmaz(veri):
    """Bir düzeltme anahtarı, kalıplarda doğru kelime olarak geçmemeli (ör. 'anam' hariç tutulmuş mu)."""
    kalip_kelimeleri: set[str] = set()
    d = veri["kaliplar"]
    metinler = [k["kalip"] for k in d["kaliplar"]] + list(d["kumeler"].values())
    for m in metinler:
        for s in re.split(r"[\s|]+", m):
            s = s.lstrip("!").rstrip("?")
            if s and not s.startswith("@") and not s.startswith("~") and not s.endswith("*"):
                kalip_kelimeleri.add(s.replace("+", " "))
    cakisan = set(veri["yazim"]["duzeltme"]) & kalip_kelimeleri
    assert not cakisan, f"düzeltme anahtarı kalıpta da geçiyor: {cakisan}"
