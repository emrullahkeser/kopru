from datetime import datetime
from enum import StrEnum

from sqlalchemy import Index, text
from sqlmodel import Field, SQLModel

from app.models.ortak import UtcZaman, secenek, simdi


class Rol(StrEnum):
    REHBER = "rehber"
    OGRENCI = "ogrenci"
    VELI = "veli"


class YasGrubu(StrEnum):
    ORTAOKUL = "ortaokul"
    LISE = "lise"
    UNIVERSITE = "universite"


class RizaTuru(StrEnum):
    SES_KAYDI = "ses_kaydi"
    AKUSTIK_ANALIZ = "akustik_analiz"
    OLCEK = "olcek"


class RizaVeren(StrEnum):
    OGRENCI = "ogrenci"
    VELI = "veli"


class RizaDurumu(StrEnum):
    VERILDI = "verildi"
    GERI_CEKILDI = "geri_cekildi"


class Kullanici(SQLModel, table=True):
    __tablename__ = "kullanici"

    id: int | None = Field(default=None, primary_key=True)
    kullanici_adi: str = Field(unique=True)
    parola_ozeti: str = Field(repr=False)
    rol: Rol = Field(sa_type=secenek(Rol))
    gorunen_ad_sifreli: bytes = Field(repr=False)
    aktif: bool = True
    # Artınca kullanıcının bütün oturumları kapanır.
    oturum_surumu: int = 0
    olusturma: datetime = Field(default_factory=simdi, sa_type=UtcZaman)


class Ogrenci(SQLModel, table=True):
    __tablename__ = "ogrenci"

    id: int | None = Field(default=None, primary_key=True)
    kullanici_id: int = Field(foreign_key="kullanici.id", unique=True)
    takma_ad: str = Field(unique=True)
    yas_grubu: YasGrubu = Field(sa_type=secenek(YasGrubu))
    resit_degil: bool = True
    sinif: str
    rehber_id: int | None = Field(default=None, foreign_key="kullanici.id", index=True)
    atama_zamani: datetime | None = Field(default=None, sa_type=UtcZaman)
    yedek_rehber_id: int | None = Field(default=None, foreign_key="kullanici.id", index=True)


class VeliOgrenci(SQLModel, table=True):
    __tablename__ = "veli_ogrenci"

    veli_id: int = Field(foreign_key="kullanici.id", primary_key=True)
    ogrenci_id: int = Field(foreign_key="ogrenci.id", primary_key=True, index=True)


class Riza(SQLModel, table=True):
    """Geri çekilen rıza satırı kalır; yeniden verilen rıza yeni satırdır."""

    __tablename__ = "riza"
    __table_args__ = (
        Index(
            "uq_riza_gecerli",
            "ogrenci_id",
            "tur",
            "veren_id",
            unique=True,
            sqlite_where=text("durum = 'verildi'"),
            postgresql_where=text("durum = 'verildi'"),
        ),
    )

    id: int | None = Field(default=None, primary_key=True)
    ogrenci_id: int = Field(foreign_key="ogrenci.id", index=True)
    tur: RizaTuru = Field(sa_type=secenek(RizaTuru))
    veren: RizaVeren = Field(sa_type=secenek(RizaVeren))
    veren_id: int = Field(foreign_key="kullanici.id", index=True)
    durum: RizaDurumu = Field(default=RizaDurumu.VERILDI, sa_type=secenek(RizaDurumu))
    zaman: datetime = Field(default_factory=simdi, sa_type=UtcZaman)
    geri_cekme_zamani: datetime | None = Field(default=None, sa_type=UtcZaman)
