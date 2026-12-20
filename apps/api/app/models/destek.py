"""Ölçek, hedef, görüşme isteği, veli iletişimi ve okul verisi."""

from datetime import date, datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlmodel import Field, SQLModel

from app.models.gorusme import Uretici
from app.models.kimlik import YasGrubu
from app.models.ortak import Json, UtcZaman, secenek, simdi


class IzinDurumu(StrEnum):
    BEKLENIYOR = "bekleniyor"
    ALINDI = "alindi"


class UygulamaDurumu(StrEnum):
    ATANDI = "atandi"
    TAMAMLANDI = "tamamlandi"


class KaliteDurumu(StrEnum):
    GUVENILIR = "guvenilir"
    SUPHELI = "supheli"
    GECERSIZ = "gecersiz"


class HedefDurumu(StrEnum):
    AKTIF = "aktif"
    TAMAM = "tamam"


class IstekDurumu(StrEnum):
    BEKLIYOR = "bekliyor"
    GORULDU = "goruldu"
    PLANLANDI = "planlandi"
    KAPANDI = "kapandi"


class TalepDurumu(StrEnum):
    ONAY_BEKLIYOR = "onay_bekliyor"
    ONAYLANDI = "onaylandi"
    REDDEDILDI = "reddedildi"


class VeliYanitKodu(StrEnum):
    GORUSMEYE_GELEBILIRIM = "gorusmeye_gelebilirim"
    AKSAM_ARAYIN = "aksam_arayin"
    KONUSMAK_ISTIYORUM = "konusmak_istiyorum"


class Olcek(SQLModel, table=True):
    """`ad` yalnızca rehbere, `ogrenci_ekran_adi` öğrenciye gösterilir."""

    __tablename__ = "olcek"

    id: int | None = Field(default=None, primary_key=True)
    kod: str = Field(unique=True)
    ad: str
    ogrenci_ekran_adi: str
    yas_grubu: YasGrubu = Field(sa_type=secenek(YasGrubu), index=True)
    madde_sayisi: int
    maddeler_json: list = Field(sa_type=Json)
    alt_boyutlar_json: list = Field(sa_type=Json)
    ters_maddeler_json: list = Field(default_factory=list, sa_type=Json)
    kesmeler_json: dict | None = Field(default=None, sa_type=Json)
    kaynak: str
    izin_durumu: IzinDurumu = Field(default=IzinDurumu.BEKLENIYOR, sa_type=secenek(IzinDurumu))


class OlcekUygulama(SQLModel, table=True):
    __tablename__ = "olcek_uygulama"

    id: int | None = Field(default=None, primary_key=True)
    ogrenci_id: int = Field(foreign_key="ogrenci.id", index=True)
    olcek_id: int = Field(foreign_key="olcek.id", index=True)
    atayan_id: int = Field(foreign_key="kullanici.id")
    durum: UygulamaDurumu = Field(default=UygulamaDurumu.ATANDI, sa_type=secenek(UygulamaDurumu))
    yanitlar_sifreli: bytes | None = Field(default=None, repr=False)
    madde_sureleri_json: list | None = Field(default=None, sa_type=Json)
    alt_puanlar_json: dict | None = Field(default=None, sa_type=Json, repr=False)
    kalite_durumu: KaliteDurumu | None = Field(default=None, sa_type=secenek(KaliteDurumu))
    zaman: datetime = Field(default_factory=simdi, sa_type=UtcZaman)


class Hedef(SQLModel, table=True):
    __tablename__ = "hedef"

    id: int | None = Field(default=None, primary_key=True)
    ogrenci_id: int = Field(foreign_key="ogrenci.id", index=True)
    metin: str
    durum: HedefDurumu = Field(default=HedefDurumu.AKTIF, sa_type=secenek(HedefDurumu))
    olusturma: datetime = Field(default_factory=simdi, sa_type=UtcZaman)


class GorusmeIstegi(SQLModel, table=True):
    __tablename__ = "gorusme_istegi"

    id: int | None = Field(default=None, primary_key=True)
    ogrenci_id: int = Field(foreign_key="ogrenci.id", index=True)
    not_sifreli: bytes | None = Field(default=None, repr=False)
    zaman: datetime = Field(default_factory=simdi, sa_type=UtcZaman)
    durum: IstekDurumu = Field(default=IstekDurumu.BEKLIYOR, sa_type=secenek(IstekDurumu), index=True)


class VeliTalebi(SQLModel, table=True):
    __tablename__ = "veli_talebi"
    __table_args__ = (
        # Onaylayan kişi ve metin olmadan talep "onaylandi" olamaz.
        CheckConstraint(
            "durum <> 'onaylandi' OR (onaylanan_metin IS NOT NULL AND onaylayan_id IS NOT NULL)",
            name="ck_veli_talebi_onay",
        ),
    )

    id: int | None = Field(default=None, primary_key=True)
    ogrenci_id: int = Field(foreign_key="ogrenci.id", index=True)
    durum: TalepDurumu = Field(default=TalepDurumu.ONAY_BEKLIYOR, sa_type=secenek(TalepDurumu), index=True)
    girdi_json: dict = Field(sa_type=Json)
    taslak: str | None = None
    uretici: Uretici | None = Field(default=None, sa_type=secenek(Uretici))
    onaylanan_metin: str | None = None
    onaylayan_id: int | None = Field(default=None, foreign_key="kullanici.id")
    zaman: datetime = Field(default_factory=simdi, sa_type=UtcZaman)


class VeliYaniti(SQLModel, table=True):
    __tablename__ = "veli_yaniti"

    id: int | None = Field(default=None, primary_key=True)
    talep_id: int = Field(foreign_key="veli_talebi.id", index=True)
    veli_id: int = Field(foreign_key="kullanici.id")
    yanit_kodu: VeliYanitKodu = Field(sa_type=secenek(VeliYanitKodu))
    zaman: datetime = Field(default_factory=simdi, sa_type=UtcZaman)


class OkulVerisi(SQLModel, table=True):
    """`hafta`, haftanın pazartesi günüdür."""

    __tablename__ = "okul_verisi"
    __table_args__ = (UniqueConstraint("ogrenci_id", "hafta"),)

    id: int | None = Field(default=None, primary_key=True)
    ogrenci_id: int = Field(foreign_key="ogrenci.id")
    hafta: date
    devamsizlik_gun: float = 0
    not_ortalamasi: float | None = None
