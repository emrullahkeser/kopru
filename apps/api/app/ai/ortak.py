"""Bütün adaptörlerin ortak türleri: ses biçimi, ayar, durum ve hatalar.

Ses her zaman bellekte 16 kHz, mono, float32, [-1, 1] aralığında numpy dizisidir.
Dosya çözme, yeniden örnekleme ve şifre çözme çağıranın işidir; adaptörler dosya yolu almaz.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Protocol, TypeAlias

import numpy as np
import numpy.typing as npt

ORNEKLEME_HIZI = 16_000

Ses: TypeAlias = npt.NDArray[np.float32]
Konusmaci: TypeAlias = Literal["rehber", "ogrenci", "bilinmiyor"]


class AdaptorYuklenemedi(RuntimeError):
    """İstenen adaptör kurulamadı. Çağıran bunu göstermeli, kendiliğinden mock'a geçmemeli."""


class SesBicimiHatasi(ValueError):
    """Ses 16 kHz mono float32 sözleşmesine uymuyor."""


@dataclass(frozen=True, slots=True)
class AdaptorAyari:
    """Bir adaptörün ayarı. Uygulama yapılandırmasını (config) çağıran buna çevirir."""

    kip: str  # gercek | mock
    model: str = ""
    revizyon: str = ""
    cihaz: str = "cuda"
    hesap_turu: str = ""
    model_dizini: str = ""
    sicak_tut: bool = True
    hf_token: str = field(default="", repr=False)


@dataclass(frozen=True, slots=True)
class AdaptorDurumu:
    """Sistem durumu ekranı için (M20)."""

    bilesen: str
    kip: str
    model_surumu: str
    yedek: bool = False
    aciklama: str = ""


class Adaptor(Protocol):
    @property
    def model_surumu(self) -> str: ...

    def durum(self) -> AdaptorDurumu: ...


class MockTemeli:
    """Mock adaptörlerin ortak durumu."""

    bilesen = ""
    surum = "mock-1"

    @property
    def model_surumu(self) -> str:
        return self.surum

    def durum(self) -> AdaptorDurumu:
        return AdaptorDurumu(self.bilesen, "mock", self.model_surumu, aciklama="Sentetik demo çıktısı")


def mock_mu(bilesen: str, ayar: AdaptorAyari) -> bool:
    """Kip `mock` ise True, `gercek` ise False; başka değer hatadır."""
    if ayar.kip not in ("gercek", "mock"):
        raise ValueError(f"{bilesen}: adaptör kipi 'gercek' veya 'mock' olmalı, gelen: {ayar.kip!r}")
    return ayar.kip == "mock"


def gercek_yok(bilesen: str) -> AdaptorYuklenemedi:
    return AdaptorYuklenemedi(
        f"{bilesen}: gerçek adaptör henüz yazılmadı (P5a). Mock kullanmak için kipi açıkça 'mock' yapın."
    )


def ses_dogrula(ses: Ses) -> float:
    """Ses sözleşmesini denetler, süreyi saniye olarak döndürür."""
    if not isinstance(ses, np.ndarray) or ses.ndim != 1 or ses.dtype != np.float32:
        raise SesBicimiHatasi("Ses, 16 kHz mono float32 tek boyutlu numpy dizisi olmalı.")
    if ses.size == 0:
        raise SesBicimiHatasi("Ses boş.")
    if not np.isfinite(ses).all():
        raise SesBicimiHatasi("Ses sonlu olmayan değer içeriyor.")
    return ses.size / ORNEKLEME_HIZI


def ortusme(a1: float, a2: float, b1: float, b2: float) -> float:
    """İki zaman aralığının örtüşme süresi (sn)."""
    return max(0.0, min(a2, b2) - max(a1, b1))
