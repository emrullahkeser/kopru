"""VAD, konuşmacı ayırma ve STT sonuçlarını tek bölüm listesinde birleştirir.

Üçünün bölümlemesi farklıdır. Asıl birim STT bölümüdür; gerektiğinde bölünür:
- Her kelime, ortasının düştüğü konuşmacı aralığını alır. Konuşmacı değişince veya kelimeler arasında
  `BOLME_DURAKSAMASI_SN` kadar boşluk olunca bölüm ayrılır.
- Aynı STT bölümünde iki yanı aynı konuşmacı olan tek kelime, o konuşmacıya katılır.
- Konuşmacı güveni eşik altındaysa bölüm "bilinmiyor" olur ve akustik analize girmez.
- Duraksama VAD'dendir: her VAD boşluğu, hemen ardından başlayan tek bölüme yazılır.
- VAD'nin konuşma dediği ama STT'nin metin vermediği yer boş metinli ve 0 güvenli bölüm olur
  ("manuel doğrulama önerilir"); böylece çevrilemeyen konuşma gözden kaçmaz.
- VAD'nin konuşma görmediği yerdeki STT metni atılmaz (acil kural onu da görür), güveni düşürülür.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, replace
from itertools import pairwise

from .diarization import KonusmaciBolumu, KonusmaciSonucu
from .ortak import Konusmaci, ortusme
from .stt import Kelime, SttSonucu
from .vad import VadSonucu

BOLME_DURAKSAMASI_SN = 1.0
KONUSMACI_GUVEN_ESIGI = 0.5
VAD_DISI_GUVEN_TAVANI = 0.3
_TOLERANS_SN = 0.5


@dataclass(frozen=True, slots=True)
class DokumBolumu:
    """`segment` tablosunun ham (maskelenmemiş) karşılığı; diske yazılmaz."""

    sira: int
    baslangic: float
    bitis: float
    konusmaci: Konusmaci
    konusmaci_guven: float
    kume: str | None
    metin: str = field(repr=False)
    stt_guven: float
    duraksama_oncesi_sn: float | None  # akustik rıza yoksa None (ADR-045)
    notr_acilis: bool


@dataclass(frozen=True, slots=True)
class _Etiket:
    konusmaci: Konusmaci
    kume: str | None
    guven: float

    @property
    def kimlik(self) -> tuple[str, str | None]:
        return self.konusmaci, self.kume


def _etiketle(bas: float, son: float, konusmacilar: Iterable[KonusmaciBolumu]) -> _Etiket:
    """Aralıkla en çok örtüşen konuşmacı; güven, örtüşme payıyla çarpılır."""
    k = max(konusmacilar, key=lambda k: ortusme(bas, son, k.baslangic, k.bitis), default=None)
    uzunluk = ortusme(bas, son, k.baslangic, k.bitis) if k else 0.0
    if k is None or uzunluk == 0:
        return _Etiket("bilinmiyor", None, 0.0)
    return _Etiket(k.konusmaci, k.kume, k.guven * min(1.0, uzunluk / (son - bas)))


def _gruplar(
    kelimeler: Sequence[Kelime], konusmacilar: Sequence[KonusmaciBolumu]
) -> list[tuple[_Etiket, list[Kelime]]]:
    """Kelimeleri konuşmacı değişimi ve uzun boşluklardan böler; güven, kelimelerin ortalamasıdır."""
    etiketler = []
    for k in kelimeler:
        orta = (k.baslangic + k.bitis) / 2
        etiketler.append(_etiketle(orta - 0.005, orta + 0.005, konusmacilar))
    for i in range(1, len(etiketler) - 1):
        once, sonra = etiketler[i - 1], etiketler[i + 1]
        if once.kimlik == sonra.kimlik != etiketler[i].kimlik:
            etiketler[i] = replace(once, guven=min(once.guven, sonra.guven, etiketler[i].guven))

    ciftler = list(zip(etiketler, kelimeler, strict=True))
    parcalar = [[ciftler[0]]]
    for (onceki_e, onceki_k), (e, k) in pairwise(ciftler):
        if e.kimlik != onceki_e.kimlik or k.baslangic - onceki_k.bitis >= BOLME_DURAKSAMASI_SN:
            parcalar.append([])
        parcalar[-1].append((e, k))
    return [(replace(p[0][0], guven=sum(e.guven for e, _ in p) / len(p)), [k for _, k in p]) for p in parcalar]


def dokum_bolumleri(
    vad: VadSonucu,
    konusmaci: KonusmaciSonucu,
    stt: SttSonucu,
    *,
    duraksama_olc: bool,
    notr_acilis_bitis_sn: float = 0.0,
    konusmaci_guven_esigi: float = KONUSMACI_GUVEN_ESIGI,
) -> tuple[DokumBolumu, ...]:
    """`duraksama_olc`, öğrencinin geçerli `akustik_analiz` rızası varsa True verilir."""
    ham: list[tuple[float, float, _Etiket, str, float]] = []
    for b in stt.bolumler:
        if not b.metin.strip():
            continue
        konusma_var = any(ortusme(b.baslangic, b.bitis, v.baslangic, v.bitis) > 0 for v in vad.bolumler)
        guven = b.stt_guven if konusma_var else min(b.stt_guven, VAD_DISI_GUVEN_TAVANI)
        if b.kelimeler:
            for etiket, kelimeler in _gruplar(b.kelimeler, konusmaci.bolumler):
                metin = " ".join(k.metin.strip() for k in kelimeler)
                ham.append((kelimeler[0].baslangic, kelimeler[-1].bitis, etiket, metin, guven))
        else:
            bitis = max(b.bitis, b.baslangic + 0.01)
            ham.append((b.baslangic, bitis, _etiketle(b.baslangic, bitis, konusmaci.bolumler), b.metin.strip(), guven))

    metinli = list(ham)
    for v in vad.bolumler:
        sure = v.bitis - v.baslangic
        kapsanan = sum(ortusme(v.baslangic, v.bitis, bas, son) for bas, son, *_ in metinli)
        if sure >= 1.0 and kapsanan < 0.1 * sure:
            ham.append((v.baslangic, v.bitis, _etiketle(v.baslangic, v.bitis, konusmaci.bolumler), "", 0.0))
    ham.sort(key=lambda h: h[:2])

    duraksama = [0.0] * len(ham)
    for v in vad.bolumler:
        i = min(range(len(ham)), key=lambda i: abs(ham[i][0] - v.baslangic), default=None)
        if i is not None and abs(ham[i][0] - v.baslangic) <= _TOLERANS_SN:
            duraksama[i] = max(duraksama[i], v.duraksama_oncesi_sn)

    return tuple(
        DokumBolumu(
            sira=i,
            baslangic=bas,
            bitis=son,
            konusmaci=e.konusmaci if e.guven >= konusmaci_guven_esigi else "bilinmiyor",
            konusmaci_guven=round(e.guven, 3),
            kume=e.kume,
            metin=metin,
            stt_guven=guven,
            duraksama_oncesi_sn=duraksama[i] if duraksama_olc else None,
            notr_acilis=son <= notr_acilis_bitis_sn,
        )
        for i, (bas, son, e, metin, guven) in enumerate(ham)
    )
