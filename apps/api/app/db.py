"""Veritabanı motoru, oturumlar ve tablo oluşturma."""

from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

from sqlalchemy import Connection, Engine, event
from sqlmodel import Session, SQLModel, create_engine

from app import models  # noqa: F401  (tabloları metadata'ya kaydeder)
from app.config import ayarlar

_YAZMA = "kopru_yazma"


@lru_cache
def motor() -> Engine:
    # hide_parameters: hata iletileri ve günlükler sorgu değerlerini (metin, not) içermez.
    # max_overflow: bir istek okuma oturumu açıkken yazma işlemi de açabilir. Havuz sınırlı olsaydı
    # istekler birbirinin bağlantısını beklerdi; sayıyı iş parçacığı havuzu zaten sınırlar.
    yeni = create_engine(ayarlar().database_url, hide_parameters=True, max_overflow=-1)
    if yeni.dialect.name == "sqlite":
        Path(yeni.url.database).parent.mkdir(parents=True, exist_ok=True)
        event.listen(yeni, "connect", _sqlite_ayarla)
        event.listen(yeni, "begin", _sqlite_basla)
    return yeni


def _sqlite_ayarla(baglanti, _kayit) -> None:
    baglanti.isolation_level = None  # BEGIN komutunu _sqlite_basla verir
    for pragma in ("busy_timeout=10000", "journal_mode=WAL", "foreign_keys=ON", "secure_delete=ON"):
        baglanti.execute(f"PRAGMA {pragma}").close()


def _sqlite_basla(baglanti: Connection) -> None:
    yazma = baglanti.get_execution_options().get(_YAZMA)
    baglanti.exec_driver_sql("BEGIN IMMEDIATE" if yazma else "BEGIN")


def tablolari_olustur() -> None:
    # Tek yazma işlemi: API ve işçi aynı anda açılırsa tablolar iki kez oluşturulmaya çalışılmaz.
    with motor().connect().execution_options(**{_YAZMA: True}) as baglanti, baglanti.begin():
        SQLModel.metadata.create_all(baglanti)


def oturum_al() -> Iterator[Session]:
    """FastAPI bağımlılığı. İşlemi (commit) çağıran tamamlar."""
    with Session(motor()) as oturum:
        yield oturum


@contextmanager
def yazma_islemi() -> Iterator[Session]:
    """Yazma kilidini baştan alan işlem: hatasız biterse commit, hatada rollback.

    "Oku, sonra yaz" adımları (denetim zinciri, seed) için. Aynı istekte açık ve
    yazmış başka bir oturum varken kullanılmaz; kilidi birbirlerinden beklerler.
    """
    with Session(motor()) as oturum, oturum.begin():
        oturum.connection(execution_options={_YAZMA: True})
        yield oturum


def yazma_islemi_mi(oturum: Session) -> bool:
    return oturum.in_transaction() and bool(oturum.connection().get_execution_options().get(_YAZMA))
