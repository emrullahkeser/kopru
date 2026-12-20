"""Yalnızca rehber öğretmene dönen yanıtlar."""

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel

from app.models import (
    GorusmeDurumu,
    GorusmeTuru,
    HedefDurumu,
    KaliteDurumu,
    ReferansDurumu,
    RizaTuru,
    RizaVeren,
    UygulamaDurumu,
    YasGrubu,
)


class AtamaDurumu(StrEnum):
    BENIM = "benim"
    BOS = "bos"
    KILITLI = "kilitli"


class OgrenciSatiri(BaseModel):
    """Her rehbere açık alanlar. Atanan rehbere ilişkin alan eklenmez (ADR-040)."""

    id: int
    ad: str
    sinif: str
    durum: AtamaDurumu


class RizaDurumuOzeti(BaseModel):
    tur: RizaTuru
    gecerli: bool
    eksik: list[RizaVeren]


class ReferansOzeti(BaseModel):
    durum: ReferansDurumu
    toplam_saniye: float


class GorusmeOzeti(BaseModel):
    id: int
    tarih: datetime
    tur: GorusmeTuru
    durum: GorusmeDurumu
    ozet_onaylandi: bool


class OlcekUygulamaOzeti(BaseModel):
    id: int
    ad: str
    durum: UygulamaDurumu
    kalite_durumu: KaliteDurumu | None
    zaman: datetime


class HedefOzeti(BaseModel):
    id: int
    metin: str
    durum: HedefDurumu


class OgrenciDetayi(BaseModel):
    id: int
    ad: str
    sinif: str
    yas_grubu: YasGrubu
    resit_degil: bool
    atama_zamani: datetime
    rizalar: list[RizaDurumuOzeti]
    referans: ReferansOzeti
    gorusmeler: list[GorusmeOzeti]
    olcekler: list[OlcekUygulamaOzeti]
    hedefler: list[HedefOzeti]
