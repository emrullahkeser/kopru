"""Konuşmacı ayırma arayüzü ve mock'u (docs/04 3.2)."""

from __future__ import annotations

import hashlib
from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from typing import Literal, Protocol

import numpy as np

from .mock_veri import gorusme_coz
from .ortak import Adaptor, AdaptorAyari, Konusmaci, MockTemeli, Ses, mock_mu, ses_dogrula
from .vad import VadBolumu

Yontem = Literal["pyannote", "rehber_ornegi", "iki_kume", "mock"]


@dataclass(frozen=True, slots=True)
class KonusmaciBolumu:
    baslangic: float
    bitis: float
    konusmaci: Konusmaci
    guven: float
    kume: str  # ham küme etiketi; "bu benim" seçimi bununla yapılır


@dataclass(frozen=True, slots=True)
class KonusmaciSonucu:
    bolumler: tuple[KonusmaciBolumu, ...]
    yontem: Yontem
    rehber_secimi_gerekli: bool  # True ise bütün bölümler "bilinmiyor" gelir
    model_surumu: str


@dataclass(frozen=True, slots=True)
class KonusmaciGommesi:
    """Rehber ses örneğinin gömmesi. Biyometrik veridir; çağıran şifreli saklar."""

    vektor: np.ndarray = field(repr=False)  # float32, L2 normlu
    guven: float
    model_surumu: str


class KonusmaciAyirici(Adaptor, Protocol):
    def ayir(
        self, ses: Ses, bolumler: Sequence[VadBolumu], rehber_gommesi: KonusmaciGommesi | None = None
    ) -> KonusmaciSonucu: ...

    def gomme_cikar(self, ses: Ses) -> KonusmaciGommesi:
        """Yaklaşık 10 saniyelik rehber örneğinden gömme çıkarır; sesi saklamaz."""
        ...


def rehber_kumesini_uygula(sonuc: KonusmaciSonucu, rehber_kumesi: str) -> KonusmaciSonucu:
    """Rehberin "bu benim" seçimini uygular: seçilen küme rehber, diğerleri öğrenci olur."""
    if rehber_kumesi not in {b.kume for b in sonuc.bolumler}:
        raise ValueError("Seçilen küme bu görüşmede yok.")
    bolumler = tuple(
        replace(b, konusmaci="rehber" if b.kume == rehber_kumesi else "ogrenci") for b in sonuc.bolumler
    )
    return replace(sonuc, bolumler=bolumler, rehber_secimi_gerekli=False)


class MockKonusmaciAyirici(MockTemeli):
    bilesen = "diarization"

    def ayir(
        self, ses: Ses, bolumler: Sequence[VadBolumu], rehber_gommesi: KonusmaciGommesi | None = None
    ) -> KonusmaciSonucu:
        sure = ses_dogrula(ses)
        kume = {"rehber": "K0", "ogrenci": "K1", "bilinmiyor": "K2"}
        sonuc = tuple(
            KonusmaciBolumu(r.baslangic, r.bitis, r.konusmaci, r.konusmaci_guven, kume[r.konusmaci])
            for r in gorusme_coz(ses).kirp(sure)
        )
        return KonusmaciSonucu(sonuc, "mock", False, self.model_surumu)

    def gomme_cikar(self, ses: Ses) -> KonusmaciGommesi:
        ses_dogrula(ses)
        tohum = int.from_bytes(hashlib.sha256(ses.tobytes()).digest()[:8], "little")
        vektor = np.random.default_rng(tohum).standard_normal(192).astype(np.float32)
        return KonusmaciGommesi(vektor / np.linalg.norm(vektor), 0.9, self.model_surumu)


def konusmaci_ayirici_olustur(ayar: AdaptorAyari) -> KonusmaciAyirici:
    if mock_mu("diarization", ayar):
        return MockKonusmaciAyirici()
    from .gercek import WeSpeakerAyirici  # ağır kitaplıklar yalnızca gerçek kipte

    return WeSpeakerAyirici(ayar)
