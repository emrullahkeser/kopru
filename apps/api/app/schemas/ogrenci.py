"""Yalnızca öğrencinin kendisine dönen yanıtlar: sinyal, kart ve uyarı alanı eklenmez (ADR-040)."""

from datetime import datetime

from pydantic import BaseModel


class OgrenciGorusmesi(BaseModel):
    id: int
    tarih: datetime
    # Yalnızca rehberin onayladığı özet.
    ozet: str | None
