from datetime import datetime
from enum import StrEnum

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel

from app.models.ortak import Json, UtcZaman, secenek, simdi


class GorusmeTuru(StrEnum):
    KALIBRASYON = "kalibrasyon"
    NORMAL = "normal"


class GorusmeDurumu(StrEnum):
    YUKLENDI = "yuklendi"
    ISLENIYOR = "isleniyor"
    HAZIR = "hazir"
    HATA = "hata"


class Uretici(StrEnum):
    CLAUDE = "claude"
    YEREL = "yerel"
    SABLON = "sablon"


class IsAdimi(StrEnum):
    ON_ISLEME = "on_isleme"
    KONUSMACI_AYIRMA = "konusmaci_ayirma"
    DOKUM_KURAL_MASKE = "dokum_kural_maske"
    AKUSTIK_SINYAL = "akustik_sinyal"
    METIN_SINYALI = "metin_sinyali"
    REFERANS_CIZGISI = "referans_cizgisi"
    KART = "kart"
    OZET_TASLAGI = "ozet_taslagi"


class IsDurumu(StrEnum):
    BEKLIYOR = "bekliyor"
    CALISIYOR = "calisiyor"
    BITTI = "bitti"
    HATA = "hata"


class Konusmaci(StrEnum):
    REHBER = "rehber"
    OGRENCI = "ogrenci"
    BILINMIYOR = "bilinmiyor"


class ReferansDurumu(StrEnum):
    YETERSIZ = "yetersiz"
    HAZIR = "hazir"


class GeriBildirimTuru(StrEnum):
    GEREKLI = "gerekli"
    GEREKSIZ = "gereksiz"
    ISTISNA = "istisna"


class Gorusme(SQLModel, table=True):
    __tablename__ = "gorusme"

    id: int | None = Field(default=None, primary_key=True)
    ogrenci_id: int = Field(foreign_key="ogrenci.id", index=True)
    rehber_id: int = Field(foreign_key="kullanici.id", index=True)
    tarih: datetime = Field(sa_type=UtcZaman)
    tur: GorusmeTuru = Field(default=GorusmeTuru.NORMAL, sa_type=secenek(GorusmeTuru))
    durum: GorusmeDurumu = Field(sa_type=secenek(GorusmeDurumu))
    ses_yolu: str | None = None
    ses_silinme_zamani: datetime | None = Field(default=None, sa_type=UtcZaman, index=True)
    sure_sn: float | None = None
    rehber_notu_maskeli: str | None = None
    ozet_taslak: str | None = None
    ozet_onayli: str | None = None
    ozet_uretici: Uretici | None = Field(default=None, sa_type=secenek(Uretici))
    llm_kapali: bool = False


class Is(SQLModel, table=True):
    """Kuyruk kaydı. `hata` yalnızca hata türünü anlatır; ham metin içermez."""

    __tablename__ = "is"
    __table_args__ = (UniqueConstraint("gorusme_id", "adim"),)

    id: int | None = Field(default=None, primary_key=True)
    gorusme_id: int = Field(foreign_key="gorusme.id")
    adim: IsAdimi = Field(sa_type=secenek(IsAdimi))
    durum: IsDurumu = Field(default=IsDurumu.BEKLIYOR, sa_type=secenek(IsDurumu), index=True)
    deneme: int = 0
    hata: str | None = None
    sure_ms: int | None = None
    alt_sureler_json: dict | None = Field(default=None, sa_type=Json)


class Segment(SQLModel, table=True):
    __tablename__ = "segment"
    __table_args__ = (UniqueConstraint("gorusme_id", "sira"),)

    id: int | None = Field(default=None, primary_key=True)
    gorusme_id: int = Field(foreign_key="gorusme.id")
    sira: int
    konusmaci: Konusmaci = Field(default=Konusmaci.BILINMIYOR, sa_type=secenek(Konusmaci))
    baslangic: float
    bitis: float
    metin_maskeli: str | None = None
    stt_guven: float | None = None
    duraksama_oncesi_sn: float | None = None
    notr_acilis: bool = False
    surumler_json: dict = Field(default_factory=dict, sa_type=Json)


class AkustikSinyal(SQLModel, table=True):
    """Değerler öğrencinin `akustik` anahtarıyla şifrelidir."""

    __tablename__ = "akustik_sinyal"

    id: int | None = Field(default=None, primary_key=True)
    segment_id: int = Field(foreign_key="segment.id", unique=True)
    degerler_sifreli: bytes = Field(repr=False)
    model_surumu: str


class RehberSesOrnegi(SQLModel, table=True):
    __tablename__ = "rehber_ses_ornegi"

    rehber_id: int = Field(foreign_key="kullanici.id", primary_key=True)
    gomme_sifreli: bytes = Field(repr=False)
    olusturma: datetime = Field(default_factory=simdi, sa_type=UtcZaman)


class ReferansCizgisi(SQLModel, table=True):
    """İstatistikler öğrencinin `akustik` anahtarıyla şifrelidir."""

    __tablename__ = "referans_cizgisi"

    id: int | None = Field(default=None, primary_key=True)
    ogrenci_id: int = Field(foreign_key="ogrenci.id", unique=True)
    istatistikler_sifreli: bytes = Field(repr=False)
    toplam_saniye: float = 0
    durum: ReferansDurumu = Field(default=ReferansDurumu.YETERSIZ, sa_type=secenek(ReferansDurumu))
    guncelleme: datetime = Field(default_factory=simdi, sa_type=UtcZaman)


class Kart(SQLModel, table=True):
    """Görüşme ve kriter sürümü başına tek kart; yeniden hesaplama satırı günceller."""

    __tablename__ = "kart"
    __table_args__ = (UniqueConstraint("gorusme_id", "rubric_surumu"),)

    id: int | None = Field(default=None, primary_key=True)
    gorusme_id: int = Field(foreign_key="gorusme.id")
    rubric_surumu: str
    eksen1_json: dict = Field(sa_type=Json)
    eksen2_json: dict = Field(sa_type=Json)
    eksen3_json: dict = Field(sa_type=Json)
    ses_uyari_gorulme: datetime | None = Field(default=None, sa_type=UtcZaman)
    olusturma: datetime = Field(default_factory=simdi, sa_type=UtcZaman)


class GeriBildirim(SQLModel, table=True):
    __tablename__ = "geri_bildirim"

    id: int | None = Field(default=None, primary_key=True)
    kart_id: int = Field(foreign_key="kart.id", index=True)
    rehber_id: int = Field(foreign_key="kullanici.id", index=True)
    tur: GeriBildirimTuru = Field(sa_type=secenek(GeriBildirimTuru))
    not_sifreli: bytes | None = Field(default=None, repr=False)
    zaman: datetime = Field(default_factory=simdi, sa_type=UtcZaman)
