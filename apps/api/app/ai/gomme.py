"""Metin gömme arayüzü ve mock'u (docs/04 3.5). Girdi yalnızca maskeli metindir."""

from __future__ import annotations

import re
import zlib
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal, Protocol

import numpy as np

from .ortak import Adaptor, AdaptorAyari, MockTemeli, mock_mu

# Mock'un anahtar kelime sözlüğü: konu -> küçük harfli kelime başları
KONU_SOZLUGU: dict[str, tuple[str, ...]] = {
    "aile": ("anne", "baba", "abim", "abla", "kardeş", "aile", "evde"),
    "akranlar_dislanma": ("arkadaş", "yalnız", "dışla", "kimse", "çağırm", "grup", "konuşmuyor", "tek başıma"),
    "zorbalik": ("dalga geç", "lakap", "alay", "itti", "itiyor", "sataş", "zorba"),
    "okul_uyumu": ("okula gelmek", "okula gitmek", "ders", "ödev", "devamsız", "sınıfta", "öğretmen", "bölüm"),
    "okul_disi_cevre": ("büyük çocuk", "kafede", "mahalle", "sokakta", "okuldan kaç", "takılıyor"),
    "madde": ("sigara", "alkol", "içki", "uyuşturucu"),
    "guvenlik": ("korku", "tehdit", "vuruyor", "dövüyor", "güvende", "kavga"),
    "gelecek_kaygisi": ("gelecek", "sınav", "üniversite", "meslek", "mezun", "iş bul", "kazanama"),
}
_KARMA_BOYUTU = 56


@dataclass(frozen=True, slots=True)
class GommeSonucu:
    vektorler: np.ndarray  # (metin sayısı, boyut), float32, satırlar L2 normlu; kosinüs = iç çarpım
    guven: tuple[float, ...]  # metin çok kısaysa düşük (bkz. `metin_guveni`)
    model_surumu: str


class Gomme(Adaptor, Protocol):
    konu_esigi: float  # konu eşleşmesi sayılan en düşük kosinüs; modele özgüdür

    def kodla(self, metinler: Sequence[str], tur: Literal["metin", "sorgu"] = "metin") -> GommeSonucu:
        """`sorgu`: konu prototipleri; `metin`: görüşme bölümleri. Boş listede (0, boyut) döner."""
        ...


def metin_guveni(metin: str) -> float:
    """Bir iki kelimelik yanıtın konusu güvenilir değildir: beş kelimede 1'e ulaşır."""
    return min(1.0, len(metin.split()) / 5)


class MockGomme(MockTemeli):
    bilesen = "gomme"
    konu_esigi = 0.5

    def kodla(self, metinler: Sequence[str], tur: Literal["metin", "sorgu"] = "metin") -> GommeSonucu:
        vektorler = np.zeros((len(metinler), len(KONU_SOZLUGU) + _KARMA_BOYUTU), dtype=np.float32)
        for i, metin in enumerate(metinler):
            duz = metin.replace("İ", "i").replace("I", "ı").lower()
            for j, kokler in enumerate(KONU_SOZLUGU.values()):
                vektorler[i, j] = sum(len(re.findall(rf"(?<!\w){re.escape(k)}", duz)) for k in kokler)
            kelimeler = re.findall(r"\w+", duz) or [""]
            for kelime in kelimeler:
                # crc32: Python'un hash() işlevi süreçler arasında değişir
                vektorler[i, len(KONU_SOZLUGU) + zlib.crc32(kelime.encode()) % _KARMA_BOYUTU] += 0.5 / len(kelimeler)
            vektorler[i] /= np.linalg.norm(vektorler[i])
        return GommeSonucu(vektorler, tuple(metin_guveni(m) for m in metinler), self.model_surumu)


def gomme_olustur(ayar: AdaptorAyari) -> Gomme:
    if mock_mu("gomme", ayar):
        return MockGomme()
    from .gercek import CumleGomme  # ağır kitaplıklar yalnızca gerçek kipte

    return CumleGomme(ayar)
