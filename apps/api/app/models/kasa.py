from datetime import datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, Index, UniqueConstraint, text
from sqlmodel import Field, SQLModel

from app.models.ortak import UtcZaman, secenek, simdi


class AnahtarAmaci(StrEnum):
    KASA = "kasa"
    SES = "ses"
    AKUSTIK = "akustik"


class AnahtarDurumu(StrEnum):
    AKTIF = "aktif"
    SILINDI = "silindi"


class DenetimEylemi(StrEnum):
    OGRENCI_GORUNTULEME = "ogrenci_goruntuleme"
    OGRENCI_USTLENME = "ogrenci_ustlenme"
    OGRENCI_BIRAKMA = "ogrenci_birakma"
    SES_DINLEME = "ses_dinleme"
    KASA_ACMA = "kasa_acma"
    RIZA_DEGISIKLIGI = "riza_degisikligi"
    VELI_MESAJI_ONAYI = "veli_mesaji_onayi"


class KasaAnahtar(SQLModel, table=True):
    __tablename__ = "kasa_anahtar"
    __table_args__ = (
        Index(
            "uq_kasa_anahtar_aktif",
            "ogrenci_id",
            "amac",
            unique=True,
            sqlite_where=text("durum = 'aktif'"),
            postgresql_where=text("durum = 'aktif'"),
        ),
        # Silinen anahtarın sarılı hâli satırda kalamaz (crypto-shredding).
        CheckConstraint("(durum = 'aktif') = (dek_sarili IS NOT NULL)", name="ck_kasa_anahtar_dek"),
    )

    id: int | None = Field(default=None, primary_key=True)
    ogrenci_id: int = Field(foreign_key="ogrenci.id", index=True)
    amac: AnahtarAmaci = Field(sa_type=secenek(AnahtarAmaci))
    dek_sarili: bytes | None = Field(default=None, repr=False)
    durum: AnahtarDurumu = Field(default=AnahtarDurumu.AKTIF, sa_type=secenek(AnahtarDurumu))


class KasaToken(SQLModel, table=True):
    __tablename__ = "kasa_token"
    __table_args__ = (
        UniqueConstraint("gorusme_id", "token"),
        # Denetim kaydı token_id'yi saklar; silinen numara yeniden kullanılmamalı.
        {"sqlite_autoincrement": True},
    )

    id: int | None = Field(default=None, primary_key=True)
    ogrenci_id: int = Field(foreign_key="ogrenci.id", index=True)
    token: str
    tur: str
    deger_sifreli: bytes = Field(repr=False)
    gorusme_id: int = Field(foreign_key="gorusme.id")


class ZincirKaydi(SQLModel):
    """Yalnızca eklenen kayıt; yazma ve doğrulama `services/denetim` içindedir."""

    id: int | None = Field(default=None, primary_key=True)
    zaman: datetime = Field(default_factory=simdi, sa_type=UtcZaman)
    # Benzersiz: iki kayıt aynı öncekine bağlanamaz, zincir çatallanamaz.
    onceki_ozet: str = Field(default="", unique=True)
    ozet: str = ""


class KasaDenetim(ZincirKaydi, table=True):
    __tablename__ = "kasa_denetim"

    kisi_id: int = Field(foreign_key="kullanici.id", index=True)
    ogrenci_id: int = Field(foreign_key="ogrenci.id")
    # Yabancı anahtar değil: rıza geri çekilince token silinir, denetim kaydı kalır.
    token_id: int
    gerekce: str


class DenetimLog(ZincirKaydi, table=True):
    """`hedef` yalnızca tür ve numaradır (ör. "ogrenci:12"); kişisel veri içermez."""

    __tablename__ = "denetim_log"

    kisi_id: int | None = Field(default=None, foreign_key="kullanici.id", index=True)
    eylem: DenetimEylemi = Field(sa_type=secenek(DenetimEylemi))
    hedef: str
