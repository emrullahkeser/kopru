"""Üç eksenli kart (docs/04 3.5-3.7, ADR-034). Puan toplamı yoktur; her sinyal ayrı gösterilir.

Eşikler buradadır ve arayüzden değiştirilemez. Sentetik senaryolarla ayarlandı; doğruluk kanıtı değildir.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from app.ai.duygu import AkustikSinyal
from app.ai.gomme import Gomme

SURUM = "rubric_v1"

NOTR_DUSUS = 0.30  # nötr olasılığın öğrencinin kendi olağanına göre düşüşü
OLUMSUZ_ORAN = 0.50  # üzgün, korkmuş ve kızgın olasılıklarının toplamı
HIZ_DUSUS = 0.20  # konuşma hızında göreli düşüş
ENERJI_DUSUS_DB = 6.0
ENDISE_ESIGI = 2

# Konu örnek cümleleri; öğrencinin sözleriyle anlamca karşılaştırılır.
KONULAR: dict[str, tuple[str, ...]] = {
    "aile": ("Annem ve babam evde tartışıyor.", "Evde ailemle sorun yaşıyorum.", "Babamla aram kötü."),
    "akranlar_dislanma": (
        "Kimse benimle konuşmuyor, yalnız kalıyorum.",
        "Arkadaşlarım beni gruba almıyor, dışlandım.",
        "Teneffüste tek başıma oturuyorum, arkadaşım yok.",
    ),
    "zorbalik": ("Benimle dalga geçiyorlar, lakap takıyorlar.", "Benimle alay ediyorlar.", "Beni itip sataşıyorlar."),
    "okul_uyumu": (
        "Okula gelmek istemiyorum.",
        "Dersleri kaçırdım, devamsızlığım arttı.",
        "Okulu bırakmayı düşünüyorum.",
    ),
    "okul_disi_cevre": (
        "Akşamları büyük çocuklarla kafede takılıyorum.",
        "Okuldan kaçıp sokakta geziyoruz.",
        "Mahalledeki büyük çocuklarla oturuyoruz.",
    ),
    "madde": ("Sigara içiyorlar.", "Alkol içiyorlar.", "Bana uyuşturucu teklif ettiler."),
    "guvenlik": ("Beni tehdit ettiler, korkuyorum.", "Bana vuruyorlar, kendimi güvende hissetmiyorum.", "Kavga çıktı, çok korktum."),
    "gelecek_kaygisi": (
        "Gelecekten kaygılanıyorum.",
        "Sınavı kazanamazsam ne olur diye düşünüyorum.",
        "Üniversiteye giremezsem diye korkuyorum.",
    ),
}
# Acil olmayan kaygı kalıpları: yalnızca metin sinyalidir.
_ENDISE = re.compile(
    r"okula gelmek istemiyorum|okula gitmek istemiyorum|okulu bırak|hiçbir şey anlamıyorum"
    r"|kimse benimle konuş|tek başıma|yalnız (?:kal|hisse)|çağırmadılar|beni almıyorlar|susuyorlar"
    r"|dalga geç|lakap|alay ed|herkes güldü|anlatamadım|söyleyemedim|söylemeyin"
    r"|çok kork|korkuyorum|korktum|uyuyamıyorum|yok olsam|yaşamak istemiyorum|bana vur|içimden gelmiyor"
)
_OLUMLU = re.compile(r"(?<!\w)iyiyim|sorun yok|sorun değil|sorun olmaz|sıkıntım yok|yolunda|gayet iyi|iyi olduğumu")


@dataclass(frozen=True, slots=True)
class KartBolumu:
    sira: int
    baslangic: float
    bitis: float
    konusmaci: str
    konusmaci_guven: float
    metin_maskeli: str
    stt_guven: float
    akustik: AkustikSinyal | None = None


@dataclass(frozen=True, slots=True)
class Kart:
    eksen1: dict
    eksen2: dict
    eksen3: dict


def ozellik(a: AkustikSinyal) -> list[float]:
    """Referans çizgisinde saklanan değerler: süre, nötr olasılık, hız, enerji."""
    return [a.bitis - a.baslangic, a.olasiliklar["notr"], a.hiz_hece_sn or 0.0, a.enerji_db]


def _ortalama(degerler: Sequence[Sequence[float]]) -> np.ndarray:
    d = np.array(degerler, dtype=float)
    return np.average(d[:, 1:], axis=0, weights=d[:, 0])


def _kanit(bolumler: Sequence[KartBolumu]) -> list[dict]:
    return [{"sira": b.sira, "baslangic": b.baslangic, "bitis": b.bitis} for b in bolumler[:4]]


def _kucuk(metin: str) -> str:
    return metin.replace("İ", "i").replace("I", "ı").lower()


def _konular(gomme: Gomme, bolumler: Sequence[KartBolumu]) -> list[dict]:
    if not bolumler:
        return []
    sonuc = gomme.kodla([b.metin_maskeli for b in bolumler])
    esik = gomme.konu_esigi
    cikti = []
    for konu, ornekler in KONULAR.items():
        benzerlik = (sonuc.vektorler @ gomme.kodla(ornekler, "sorgu").vektorler.T).max(axis=1)
        benzerlik = benzerlik * np.array(sonuc.guven)
        uyan = [i for i in np.argsort(-benzerlik) if benzerlik[i] >= esik]
        if uyan:
            cikti.append(
                {"konu": konu, "benzerlik": round(float(benzerlik[uyan[0]]), 2), "kanit": _kanit([bolumler[i] for i in uyan])}
            )
    return sorted(cikti, key=lambda k: -k["benzerlik"])


def kart_hesapla(
    bolumler: Sequence[KartBolumu],
    referans: Sequence[Sequence[float]],
    gomme: Gomme,
    *,
    notr_bitis_sn: float,
    akustik_izinli: bool,
    kalibrasyon_min_sn: float,
    stt_esigi: float,
    duygu_esigi: float,
    mecaz_sayisi: int,
) -> Kart:
    """`referans`, öğrencinin bu ve önceki görüşmelerindeki nötr açılış bölümlerinin `ozellik` değerleridir."""
    ogrenci = [b for b in bolumler if b.konusmaci == "ogrenci"]
    govde = [b for b in ogrenci if b.bitis > notr_bitis_sn and b.metin_maskeli]
    sesli = [b for b in govde if b.akustik]
    referans_sn = sum(r[0] for r in referans)
    kalibre = akustik_izinli and referans_sn >= kalibrasyon_min_sn

    # Ses grubu
    ses = {"ad": "akustik", "grup": "ses", "etiket": "referans", "belirgin": False, "guven": None, "ayrintilar": [], "kanit": []}
    olumsuz_ses, guvenli_ses = False, False
    if not akustik_izinli:
        ses["durum"] = "kapali"
    elif not kalibre or not sesli:
        ses["durum"] = "yetersiz"
    else:
        notr0, hiz0, enerji0 = _ortalama(referans)
        notr, hiz, enerji = _ortalama([ozellik(b.akustik) for b in sesli])
        agirlik = [b.bitis - b.baslangic for b in sesli]
        olumsuz = float(
            np.average([sum(b.akustik.olasiliklar[s] for s in ("uzgun", "korkmus", "kizgin")) for b in sesli], weights=agirlik)
        )
        guven = float(np.average([b.akustik.guven for b in sesli], weights=agirlik))
        ton = bool(notr0 - notr >= NOTR_DUSUS and olumsuz >= OLUMSUZ_ORAN)
        tempo = bool(hiz0 > 0 and (hiz0 - hiz) / hiz0 >= HIZ_DUSUS and enerji0 - enerji >= ENERJI_DUSUS_DB)
        olumsuz_ses = ton or tempo
        # Hız ve enerji doğrudan ölçümdür; model güveni yalnızca ton sonucunu sınırlar.
        guvenli_ses = tempo or guven >= duygu_esigi
        ses |= {
            "durum": "hazir",
            "belirgin": olumsuz_ses,
            "guvenilir": guvenli_ses,
            "guven": round(guven, 2),
            "ayrintilar": [
                {"ad": "hiz_hece_sn", "olagan": round(float(hiz0), 1), "simdi": round(float(hiz), 1)},
                {"ad": "enerji_db", "olagan": round(float(enerji0), 1), "simdi": round(float(enerji), 1)},
            ],
            "kanit": _kanit(sorted(sesli, key=lambda b: b.akustik.olasiliklar["notr"])) if olumsuz_ses else [],
        }

    # Metin grubu
    konular = _konular(gomme, govde)
    endiseli = [(b, len(_ENDISE.findall(_kucuk(b.metin_maskeli)))) for b in govde]
    endiseli = [(b, n) for b, n in endiseli if n]
    metin_belirgin = sum(n for _, n in endiseli) >= ENDISE_ESIGI
    metin_guven = float(np.mean([b.stt_guven for b, _ in endiseli])) if endiseli else None
    metin = {
        "ad": "metin", "grup": "metin", "etiket": "mutlak", "durum": "hazir", "belirgin": metin_belirgin,
        "guven": round(metin_guven, 2) if metin_guven is not None else None,
        "konular": konular, "kanit": _kanit([b for b, _ in endiseli]),
    }

    # Kaynak uyumsuzluğu: öneriyi değiştirmez (ADR-035).
    olumlu = sum(bool(_OLUMLU.search(_kucuk(b.metin_maskeli))) for b in govde)
    uyumsuzluk = bool(olumsuz_ses and guvenli_ses and olumlu >= 2 and not endiseli)

    dusuk = [b for b in bolumler if b.stt_guven < stt_esigi]
    eksen2 = {
        "stt_dusuk_oran": round(len(dusuk) / len(bolumler), 2) if bolumler else 1.0,
        "konusmaci_guven": round(float(np.mean([b.konusmaci_guven for b in bolumler])), 2) if bolumler else 0.0,
        "kalibrasyon": "hazir" if kalibre else "kapali" if not akustik_izinli else "yetersiz",
        "kalibrasyon_sn": round(referans_sn, 1),
        "manuel_dogrulama": bool(dusuk),
        "mecaz_sayisi": mecaz_sayisi,
    }

    # Kapılı öneri: iki bağımsız grup belirgin ve güvenleri yeterli olmalı.
    metin_guvenli = metin_guven is not None and metin_guven >= stt_esigi
    if ses["belirgin"] and metin_belirgin and guvenli_ses and metin_guvenli:
        aksiyon = "oncelikli"
    elif (ses["belirgin"] and metin_belirgin) or (metin_belirgin and not metin_guvenli):
        aksiyon = "yetersiz"
    else:
        aksiyon = "olagan"
    return Kart({"sinyaller": [ses, metin], "uyumsuzluk": uyumsuzluk}, eksen2, {"aksiyon": aksiyon})
