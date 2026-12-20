from datetime import datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, Index, UniqueConstraint
from sqlmodel import Field, SQLModel

from app.models.ortak import UtcZaman, secenek, simdi


class UyariKaynagi(StrEnum):
    SEGMENT = "segment"
    OLCEK = "olcek"
    OGRENCI_NOTU = "ogrenci_notu"
    REHBER_NOTU = "rehber_notu"


class VakaDurumu(StrEnum):
    YENI = "yeni"
    GORULDU = "goruldu"
    AKTIF_MUDAHALE = "aktif_mudahale"
    YONLENDIRILDI = "yonlendirildi"
    IZLEMEDE = "izlemede"
    KAPANDI = "kapandi"


class Oncelik(StrEnum):
    ACIL = "acil"
    ONCELIKLI = "oncelikli"
    OLAGAN = "olagan"


class Vaka(SQLModel, table=True):
    __tablename__ = "vaka"
    __table_args__ = (Index("ix_vaka_ogrenci_durum", "ogrenci_id", "durum"),)

    id: int | None = Field(default=None, primary_key=True)
    ogrenci_id: int = Field(foreign_key="ogrenci.id")
    durum: VakaDurumu = Field(default=VakaDurumu.YENI, sa_type=secenek(VakaDurumu))
    oncelik: Oncelik = Field(sa_type=secenek(Oncelik))
    sla_bitis: datetime | None = Field(default=None, sa_type=UtcZaman)
    sorumlu_rehber_id: int | None = Field(default=None, foreign_key="kullanici.id", index=True)
    llm_kapali: bool = False
    olusturma: datetime = Field(default_factory=simdi, sa_type=UtcZaman)


class VakaGecmisi(SQLModel, table=True):
    """`kisi_id` boşsa geçişi sistem yapmıştır (ör. acil kuralın açtığı vaka)."""

    __tablename__ = "vaka_gecmisi"

    id: int | None = Field(default=None, primary_key=True)
    vaka_id: int = Field(foreign_key="vaka.id", index=True)
    onceki: VakaDurumu | None = Field(default=None, sa_type=secenek(VakaDurumu))
    sonraki: VakaDurumu = Field(sa_type=secenek(VakaDurumu))
    gerekce: str
    kisi_id: int | None = Field(default=None, foreign_key="kullanici.id")
    zaman: datetime = Field(default_factory=simdi, sa_type=UtcZaman)


class AcilUyari(SQLModel, table=True):
    """Eşleşen metni içermez; yalnızca yerini ve kural kodunu gösterir."""

    __tablename__ = "acil_uyari"
    __table_args__ = (
        UniqueConstraint("gorusme_id", "sira", "kural_kodu"),
        # Benzersiz anahtarda NULL'lar farklı sayılır; görüşme bölümünde ikisi de dolu olmalı.
        CheckConstraint(
            "kaynak <> 'segment' OR (gorusme_id IS NOT NULL AND sira IS NOT NULL)",
            name="ck_acil_uyari_segment",
        ),
    )

    id: int | None = Field(default=None, primary_key=True)
    gorusme_id: int | None = Field(default=None, foreign_key="gorusme.id")
    ogrenci_id: int = Field(foreign_key="ogrenci.id", index=True)
    vaka_id: int | None = Field(default=None, foreign_key="vaka.id", index=True)
    kaynak: UyariKaynagi = Field(sa_type=secenek(UyariKaynagi))
    kaynak_id: int | None = None
    sira: int | None = None
    kural_kodu: str
    kural_surumu: str
    zaman: datetime = Field(default_factory=simdi, sa_type=UtcZaman)
    gorulme_zamani: datetime | None = Field(default=None, sa_type=UtcZaman, index=True)
    yukseltildi: bool = False
