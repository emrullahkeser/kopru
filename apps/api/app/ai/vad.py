"""Konuşma bölümü bulma (VAD) arayüzü ve mock'u."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol

from .mock_veri import gorusme_coz
from .ortak import Adaptor, AdaptorAyari, MockTemeli, Ses, mock_mu, ses_dogrula


@dataclass(frozen=True, slots=True)
class VadBolumu:
    baslangic: float
    bitis: float
    guven: float
    duraksama_oncesi_sn: float  # önceki konuşmanın bitişinden bu yana sessizlik; ilk bölümde 0


@dataclass(frozen=True, slots=True)
class VadSonucu:
    bolumler: tuple[VadBolumu, ...]
    sure_sn: float
    model_surumu: str


class Vad(Adaptor, Protocol):
    def bol(self, ses: Ses) -> VadSonucu:
        """Konuşma bölümlerini zaman sırasıyla, örtüşmeden döndürür."""
        ...


def bolum_yap(araliklar: Iterable[tuple[float, float, float]]) -> tuple[VadBolumu, ...]:
    """(başlangıç, bitiş, güven) üçlülerinden duraksamaları hesaplanmış bölümler üretir."""
    sonuc: list[VadBolumu] = []
    for baslangic, bitis, guven in araliklar:
        onceki = sonuc[-1].bitis if sonuc else baslangic
        sonuc.append(VadBolumu(baslangic, bitis, guven, round(max(0.0, baslangic - onceki), 3)))
    return tuple(sonuc)


class MockVad(MockTemeli):
    bilesen = "vad"

    def bol(self, ses: Ses) -> VadSonucu:
        sure = ses_dogrula(ses)
        bolumler = bolum_yap((r.baslangic, r.bitis, 0.98) for r in gorusme_coz(ses).kirp(sure))
        return VadSonucu(bolumler, round(sure, 3), self.model_surumu)


def vad_olustur(ayar: AdaptorAyari) -> Vad:
    if mock_mu("vad", ayar):
        return MockVad()
    from .gercek import SileroVad  # ağır kitaplıklar yalnızca gerçek kipte

    return SileroVad(ayar)
