"""Yazıya çevirme arayüzü ve mock'u.

Metin alanları `repr` çıktısında görünmez: ham metin loga veya hata mesajına sızmamalıdır (ADR-045).
Bu sonuç diske yazılmaz; yalnızca `dokum_kural_maske` işinin belleğinde yaşar.
"""

from __future__ import annotations

import math
import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Protocol

from .mock_veri import MockReplika, gorusme_coz
from .ortak import Adaptor, AdaptorAyari, MockTemeli, Ses, mock_mu, ses_dogrula
from .vad import VadBolumu


@dataclass(frozen=True, slots=True)
class Kelime:
    metin: str = field(repr=False)
    baslangic: float
    bitis: float
    guven: float


@dataclass(frozen=True, slots=True)
class SttBolumu:
    baslangic: float
    bitis: float
    metin: str = field(repr=False)
    stt_guven: float  # exp(avg_logprob), 0-1
    kelimeler: tuple[Kelime, ...] = field(default=(), repr=False)


@dataclass(frozen=True, slots=True)
class SttSonucu:
    bolumler: tuple[SttBolumu, ...]
    dil: str
    model_surumu: str


class Stt(Adaptor, Protocol):
    def cevir(self, ses: Ses, bolumler: Sequence[VadBolumu]) -> SttSonucu:
        """Sesin tamamını Türkçe yazıya çevirir. Zamanlar sesin başına göredir.

        `bolumler` yalnızca nerede konuşma olduğunu söyler; dönen bölümler bunlarla bire bir
        değildir. Eşleme `hizalama.dokum_bolumleri` işidir.
        """
        ...


def guven_hesapla(avg_logprob: float) -> float:
    """Whisper bölüm güveni: exp(avg_logprob), en çok 1."""
    return min(1.0, math.exp(avg_logprob))


def _cumlelere_ayir(r: MockReplika) -> list[SttBolumu]:
    """Repliği cümle bölümlerine ayırır; süre harf sayısıyla orantılı paylaşılır."""
    cumleler = [c.split() for c in re.findall(r"[^.!?]+[.!?]*", r.metin)]
    birim = (r.bitis - r.baslangic) / sum(len(k) for c in cumleler for k in c)
    an, sonuc = r.baslangic, []
    for cumle in cumleler:
        kelimeler = []
        for k in cumle:
            son = an + len(k) * birim
            kelimeler.append(Kelime(k, round(an, 3), round(son, 3), r.stt_guven))
            an = son
        if kelimeler:
            sonuc.append(
                SttBolumu(kelimeler[0].baslangic, kelimeler[-1].bitis, " ".join(cumle), r.stt_guven, tuple(kelimeler))
            )
    return sonuc


class MockStt(MockTemeli):
    bilesen = "stt"

    def cevir(self, ses: Ses, bolumler: Sequence[VadBolumu]) -> SttSonucu:
        sure = ses_dogrula(ses)
        sonuc = tuple(b for r in gorusme_coz(ses).kirp(sure) for b in _cumlelere_ayir(r))
        return SttSonucu(sonuc, "tr", self.model_surumu)


def stt_olustur(ayar: AdaptorAyari) -> Stt:
    if mock_mu("stt", ayar):
        return MockStt()
    from .gercek import WhisperStt  # ağır kitaplıklar yalnızca gerçek kipte

    return WhisperStt(ayar)
