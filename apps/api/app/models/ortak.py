"""Modellerin paylaştığı sütun türleri."""

from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import JSON, DateTime, Enum
from sqlalchemy.types import TypeDecorator


def simdi() -> datetime:
    return datetime.now(UTC)


class UtcZaman(TypeDecorator):
    """Yalnızca saat dilimli zaman kabul eder; UTC saklar ve UTC döndürür."""

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("Saat dilimi olmayan zaman kaydedilemez.")
        return value.astimezone(UTC)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


def secenek(enum: type[StrEnum]) -> Enum:
    """Enum değerini metin olarak saklar; veritabanı da listeyi denetler (CHECK)."""
    return Enum(
        enum,
        values_callable=lambda e: [uye.value for uye in e],
        native_enum=False,
        create_constraint=True,
        validate_strings=True,
        length=32,
    )


# Python None, JSON 'null' yerine SQL NULL olarak yazılır.
Json = JSON(none_as_null=True)
