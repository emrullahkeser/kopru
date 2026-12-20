"""Görüşme, kart, acil uyarı ve veli mesajı yanıtları."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.models import GorusmeDurumu, Konusmaci, TalepDurumu, Uretici
from app.services.acil.vaka import Gorunum
from app.services.veli import DestekTuru, OnerilenAdim

AcilKategori = Literal["kendine_zarar", "istismar", "agir_siddet"]


class GorusmeNo(BaseModel):
    gorusme_id: int


class Kanit(BaseModel):
    sira: int
    baslangic: float
    bitis: float


class KonuSinyali(BaseModel):
    konu: str
    benzerlik: float
    kanit: list[Kanit]


class SinyalAyrintisi(BaseModel):
    ad: Literal["hiz_hece_sn", "enerji_db"]
    olagan: float
    simdi: float


class Sinyal(BaseModel):
    ad: Literal["akustik", "metin"]
    etiket: Literal["referans", "mutlak"]
    durum: Literal["hazir", "yetersiz", "kapali"]
    belirgin: bool
    guven: float | None
    ayrintilar: list[SinyalAyrintisi] = []
    konular: list[KonuSinyali] = []
    kanit: list[Kanit] = []


class Eksen1(BaseModel):
    sinyaller: list[Sinyal]
    uyumsuzluk: bool


class Eksen2(BaseModel):
    stt_dusuk_oran: float
    konusmaci_guven: float
    kalibrasyon: Literal["hazir", "yetersiz", "kapali"]
    kalibrasyon_sn: float
    manuel_dogrulama: bool
    mecaz_sayisi: int


class Eksen3(BaseModel):
    aksiyon: Literal["oncelikli", "yetersiz", "olagan"]


class KartYaniti(BaseModel):
    rubric_surumu: str
    eksen1: Eksen1
    eksen2: Eksen2
    eksen3: Eksen3


class BolumYaniti(BaseModel):
    sira: int
    baslangic: float
    bitis: float
    konusmaci: Konusmaci
    metin_maskeli: str | None
    stt_guven: float | None
    manuel_dogrulama: bool


class GorusmeUyarisi(BaseModel):
    id: int
    kural_kodu: str
    kategori: AcilKategori
    bolum_sira: int
    notu: str | None
    goruldu: bool


class GorusmeDetayi(BaseModel):
    id: int
    ogrenci_id: int
    ogrenci_ad: str
    tarih: datetime
    sure_sn: float | None
    durum: GorusmeDurumu
    acil_vaka_acik: bool
    bolumler: list[BolumYaniti]
    acil: list[GorusmeUyarisi]
    kart: KartYaniti | None
    ses_uyarisi: Literal["yok", "yeni", "goruldu"]


class SesUyarisi(BaseModel):
    gorusme_id: int
    ogrenci_ad: str
    sinif: str
    tarih: datetime
    guven: float
    ayrintilar: list[SinyalAyrintisi]
    kanit: list[Kanit]
    metin_belirgin: bool


class AcilSatiri(BaseModel):
    id: int
    ogrenci_id: int
    ogrenci_ad: str
    sinif: str
    kategori: AcilKategori
    zaman: datetime
    gorulme_zamani: datetime | None
    gorunum: Gorunum
    # Yalnızca atanmış rehberde dolu (ADR-045).
    gorusme_id: int | None
    bolum_sira: int | None


class VakaKapatmaIstegi(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    gerekce: str = Field(min_length=10, max_length=500)


class VeliTalebiIstegi(BaseModel):
    model_config = ConfigDict(extra="forbid")

    ogrenci_id: int = Field(ge=1, le=2**63 - 1)
    destek_turu: DestekTuru
    onerilen_adim: OnerilenAdim = OnerilenAdim.GORUSMEYE_DAVET


class VeliTalebiYaniti(BaseModel):
    id: int
    ogrenci_ad: str
    durum: TalepDurumu
    metin: str
    uretici: Uretici | None
    zaman: datetime
    acil_vaka_acik: bool


class OnayIstegi(BaseModel):
    model_config = ConfigDict(extra="forbid")

    metin: str = Field(min_length=1, max_length=2000)


class VeliMesaji(BaseModel):
    """Veliye dönen tek yanıt: sinyal, vaka ve öncelik alanı eklenmez (ADR-040)."""

    id: int
    ogrenci_ad: str
    gonderen: str
    metin: str
    zaman: datetime
