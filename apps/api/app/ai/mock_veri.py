"""Mock adaptörlerin senaryo verisi ve sesten senaryo çözme.

Veri `mock_verisi/senaryolar_v1.json` dosyasındadır; elle düzenlenmez, `eval_lab/senaryolar/uret.py`
üretir. Çalışma anında eval_lab'a bağımlılık yoktur.

Hangi senaryonun döneceği sesin kendisinden anlaşılır: demo sesinin ilk 0,6 saniyesinde beş kısa
tondan oluşan bir imza vardır (eşleme, iki basamak, sağlama, eşleme). Dosya özeti yerine ton
kullanılır; çünkü WAV -> MP3/M4A dönüşümünde ve yeniden örneklemede özet değişir, ton değişmez.
İmzasız seste `VARSAYILAN_SENARYO` döner.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, replace
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

from .ortak import ORNEKLEME_HIZI, Konusmaci, Ses

VERI_DOSYASI = Path(__file__).parent / "mock_verisi" / "senaryolar_v1.json"
VARSAYILAN_SENARYO = ("olagan-1", 1)

_TON_SN = 0.12
_ESLEME_HZ = 3400
_BASAMAK_HZ = tuple(700 + 300 * i for i in range(8))


@dataclass(frozen=True, slots=True)
class MockReplika:
    konusmaci: Konusmaci
    metin: str = field(repr=False)
    baslangic: float
    bitis: float
    notr_acilis: bool
    stt_guven: float
    konusmaci_guven: float
    akustik: dict[str, Any] | None = field(repr=False)  # yalnızca öğrenci repliklerinde


@dataclass(frozen=True, slots=True)
class MockGorusme:
    senaryo_id: str
    profil: str
    yas_grubu: str
    gorusme_no: int
    ses_kodu: int
    sure_sn: float
    notr_acilis_bitis_sn: float
    beklenen: dict[str, Any]
    okul_verisi: tuple[dict[str, Any], ...]
    replikalar: tuple[MockReplika, ...] = field(repr=False)

    def kirp(self, sure_sn: float) -> list[MockReplika]:
        """Sesin süresine sığan replikler; sonuncusu gerekirse kısaltılır."""
        return [
            replace(r, bitis=round(min(r.bitis, sure_sn), 3)) for r in self.replikalar if r.baslangic + 0.05 < sure_sn
        ]


@lru_cache(maxsize=1)
def _paket() -> dict[str, Any]:
    return json.loads(VERI_DOSYASI.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def gorusmeler() -> tuple[MockGorusme, ...]:
    """Bütün sentetik görüşmeler (seed ve testler için)."""
    sonuc = []
    for g in _paket()["gorusmeler"]:
        replikalar = tuple(MockReplika(**r) for r in g["replikalar"])
        sonuc.append(MockGorusme(**{**g, "okul_verisi": tuple(g["okul_verisi"]), "replikalar": replikalar}))
    return tuple(sonuc)


def varlik_sozlugu() -> dict[str, str]:
    """Senaryolarda geçen uydurma adlar: ad -> tür."""
    return dict(_paket()["varliklar"])


def gorusme_al(senaryo_id: str, gorusme_no: int = 1) -> MockGorusme:
    for g in gorusmeler():
        if (g.senaryo_id, g.gorusme_no) == (senaryo_id, gorusme_no):
            return g
    raise KeyError(f"Sentetik görüşme yok: {senaryo_id} / {gorusme_no}")


# --- Ses imzası ---


def _imza_tonlari(kod: int) -> list[int]:
    if not 0 <= kod < 64:
        raise ValueError("Ses kodu 0-63 aralığında olmalı.")
    a, b = divmod(kod, 8)
    return [_ESLEME_HZ, _BASAMAK_HZ[a], _BASAMAK_HZ[b], _BASAMAK_HZ[(3 * a + 5 * b + 1) % 8], _ESLEME_HZ]


def imza_uret(kod: int) -> Ses:
    """0,6 saniyelik ton imzası."""
    t = np.arange(round(_TON_SN * ORNEKLEME_HIZI)) / ORNEKLEME_HIZI
    zarf = np.minimum(1.0, np.minimum(t, _TON_SN - t) / 0.008)
    return np.concatenate([0.2 * zarf * np.sin(2 * np.pi * f * t) for f in _imza_tonlari(kod)]).astype(np.float32)


def _baskin_hz(parca: np.ndarray) -> int | None:
    """Parça tek bir imza tonuysa o frekans, değilse None."""
    guc = np.abs(np.fft.rfft(parca * np.hanning(parca.size))) ** 2
    if guc.sum() < 1e-3:
        return None
    hz = np.fft.rfftfreq(parca.size, 1 / ORNEKLEME_HIZI)
    tepe = hz[int(guc.argmax())]
    yakin = min((*_BASAMAK_HZ, _ESLEME_HZ), key=lambda f: abs(f - tepe))
    if abs(yakin - tepe) > 40 or guc[np.abs(hz - tepe) < 60].sum() < 0.8 * guc.sum():
        return None
    return yakin


def imza_coz(ses: Ses) -> int | None:
    """İlk saniyedeki imzayı okur; kodlayıcı gecikmesine karşı 10 ms adımla arar."""
    ton = round(_TON_SN * ORNEKLEME_HIZI)
    pencere = ton // 2
    for bas in range(0, ORNEKLEME_HIZI, ORNEKLEME_HIZI // 100):
        orta = [bas + i * ton + ton // 4 for i in range(5)]
        if orta[-1] + pencere > ses.size:
            return None
        if _baskin_hz(ses[orta[0] : orta[0] + pencere]) != _ESLEME_HZ:
            continue
        tonlar = [_baskin_hz(ses[o : o + pencere]) for o in orta]
        if tonlar[1] in _BASAMAK_HZ and tonlar[2] in _BASAMAK_HZ:
            kod = _BASAMAK_HZ.index(tonlar[1]) * 8 + _BASAMAK_HZ.index(tonlar[2])
            if tonlar == _imza_tonlari(kod):
                return kod
    return None


def gorusme_coz(ses: Ses) -> MockGorusme:
    """Sesin karşılık geldiği sentetik görüşme; tanınmayan seste varsayılan senaryo."""
    kod = imza_coz(ses)
    for g in gorusmeler():
        if g.ses_kodu == kod:
            return g
    return gorusme_al(*VARSAYILAN_SENARYO)


def demo_sesi(gorusme: MockGorusme) -> Ses:
    """İmzalı, konuşma yerine geçen uğultulu ses (gerçek konuşma değildir).

    Replikler doğru zamanda ve konuşmacıya göre farklı perdededir; bölüm dinleme ve dalga biçimi
    ekranları denenebilsin diye vardır.
    """
    uretec = np.random.default_rng(gorusme.ses_kodu)
    ses = uretec.normal(0.0, 0.0005, round(gorusme.sure_sn * ORNEKLEME_HIZI)).astype(np.float32)
    for r in gorusme.replikalar:
        a = r.akustik or {"perde_hz": 130.0, "hiz_hece_sn": 5.0, "enerji_db": -22.0}
        bas, son = round(r.baslangic * ORNEKLEME_HIZI), round(r.bitis * ORNEKLEME_HIZI)
        t = np.arange(son - bas) / ORNEKLEME_HIZI
        govde = sum(np.sin(2 * np.pi * a["perde_hz"] * k * t) / k for k in range(1, 6))
        zarf = 0.55 - 0.45 * np.cos(2 * np.pi * a["hiz_hece_sn"] * t)
        ses[bas:son] += (10 ** (a["enerji_db"] / 20) * govde * zarf).astype(np.float32)
    imza = imza_uret(gorusme.ses_kodu)
    ses[: imza.size] = imza
    return np.clip(ses, -1.0, 1.0)
