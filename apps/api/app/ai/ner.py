"""Varlık adı tanıma arayüzü ve mock'u.

Telefon, e-posta, adres kalıpları ve okulun ad listesi maskeleme servisinindir.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Literal, Protocol

from .mock_veri import varlik_sozlugu
from .ortak import Adaptor, AdaptorAyari, MockTemeli, mock_mu

VarlikTuru = Literal["KISI", "MEKAN", "KURUM", "TARIH"]


@dataclass(frozen=True, slots=True)
class Varlik:
    """`metin[baslangic:bitis]` yalnızca addır; Türkçe ek dışarıda kalır."""

    baslangic: int
    bitis: int
    metin: str = field(repr=False)
    tur: VarlikTuru
    guven: float


@dataclass(frozen=True, slots=True)
class NerSonucu:
    varliklar: tuple[tuple[Varlik, ...], ...]  # her girdi metni için, sıralı ve örtüşmeyen
    model_surumu: str


class Ner(Adaptor, Protocol):
    def bul(self, metinler: Sequence[str]) -> NerSonucu: ...


_EK = r"(?:['’]\w+|y?[ıiuüea]|[ns]?[ıiuü]n?|n?[dt][ea]n?|y?l[ea]|n[ea]|l[ae]r\w{0,5})?"
_BUYUK = re.compile(r"(?<=[a-zçğıöşü,] )[A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}")
_AD_DEGIL = {"Allah", "Türkçe", "Türkiye", "İngilizce", "Matematik", "Fen"}


def _desen(ad: str) -> re.Pattern[str]:
    """Ad; büyük/küçük harf farkı olmadan ve sık eklerle. Türkçe i/ı çiftleri ayrıca açılır."""
    cift = {"i": "[iİ]", "İ": "[iİ]", "ı": "[ıI]", "I": "[ıI]", " ": r"\s+"}
    govde = "".join(cift.get(h) or f"[{h.lower()}{h.upper()}]" for h in ad)
    return re.compile(rf"(?<!\w)({govde}){_EK}(?!\w)")


class MockNer(MockTemeli):
    """Senaryolardaki uydurma adların listesi ve cümle içindeki büyük harfli kelimeler."""

    bilesen = "ner"

    def __init__(self) -> None:
        self._adlar = [(_desen(ad), tur) for ad, tur in sorted(varlik_sozlugu().items(), key=lambda x: -len(x[0]))]

    def _tek(self, metin: str) -> tuple[Varlik, ...]:
        bulunan: list[Varlik] = []

        def ekle(bas: int, son: int, tur: VarlikTuru, guven: float) -> None:
            if all(son <= v.baslangic or bas >= v.bitis for v in bulunan):
                bulunan.append(Varlik(bas, son, metin[bas:son], tur, guven))

        for desen, tur in self._adlar:
            for m in desen.finditer(metin):
                ekle(*m.span(1), tur, 0.95)
        for m in _BUYUK.finditer(metin):
            if m.group() not in _AD_DEGIL:
                ekle(*m.span(), "KISI", 0.5)
        return tuple(sorted(bulunan, key=lambda v: v.baslangic))

    def bul(self, metinler: Sequence[str]) -> NerSonucu:
        return NerSonucu(tuple(self._tek(m) for m in metinler), self.model_surumu)


def ner_olustur(ayar: AdaptorAyari) -> Ner:
    if mock_mu("ner", ayar):
        return MockNer()
    from .gercek import BertNer  # ağır kitaplıklar yalnızca gerçek kipte

    return BertNer(ayar)
