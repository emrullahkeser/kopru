"""Ad, yer, kurum ve iletişim bilgilerini etiketle değiştirir. Bulunan değerler hiçbir yere yazılmaz."""

from __future__ import annotations

import re
from collections.abc import Sequence

from app.ai.ner import Ner

_KALIPLAR = (
    ("EPOSTA", re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")),
    ("TELEFON", re.compile(r"(?<!\d)(?:\+?90[ -]?)?0?5\d{2}[ -]?\d{3}[ -]?\d{2}[ -]?\d{2}(?!\d)")),
    ("NUMARA", re.compile(r"(?<!\d)\d{9,}(?!\d)")),
)
_ETIKET = {"KISI": "AKRAN", "MEKAN": "YER", "KURUM": "KURUM"}
# Modelin ad sandığı hitaplar; ad değildir.
_HITAP = {
    "hanım", "bey", "abi", "abla", "teyze", "amca", "dayı", "hala", "hoca", "hocam", "öğretmenim",
    "anne", "annem", "baba", "babam", "kardeşim", "dede", "dedem", "anneanne", "anneannem", "babaannem", "ablam", "abim",
}
_EK = r"(?:['’]\w+|(?:y?[ıiuüea]|[ns]?[ıiuü]n|n?[dt][ea]n?|y?l[ea]|n[ea]|l[ae]r\w{0,5})(?!\w))?"


def _kucuk(metin: str) -> str:
    return metin.replace("İ", "i").replace("I", "ı").lower()


def _desen(ad: str) -> re.Pattern[str]:
    cift = {"i": "[iİ]", "ı": "[ıI]", " ": r"\s+"}
    govde = "".join(cift.get(h) or (f"[{h}{h.upper()}]" if h.isalpha() else re.escape(h)) for h in _kucuk(ad))
    return re.compile(rf"(?<!\w){govde}(?={_EK}(?!\w))")


def maskele(metinler: Sequence[str], ner: Ner, bilinen: dict[str, str]) -> list[str]:
    """`bilinen`: ad -> etiket (ör. öğrencinin adı -> OGRENCI). Aynı ad görüşme boyunca aynı etiketi alır."""
    etiketler = {_kucuk(ad): etiket for ad, etiket in bilinen.items()}
    sayac: dict[str, int] = {}
    for varliklar in ner.bul(metinler).varliklar:
        for v in varliklar:
            ad = _kucuk(v.metin)
            if v.tur in _ETIKET and len(ad) > 1 and ad not in _HITAP and ad not in etiketler:
                tur = _ETIKET[v.tur]
                sayac[tur] = sayac.get(tur, 0) + 1
                etiketler[ad] = f"{tur}_{sayac[tur]}"
    # Uzun ad önce: "Doruk Efe", "Doruk"tan önce değişsin.
    desenler = [(_desen(ad), f"[{e}]") for ad, e in sorted(etiketler.items(), key=lambda x: -len(x[0]))]
    sonuc = []
    for metin in metinler:
        for etiket, desen in _KALIPLAR:
            metin = desen.sub(f"[{etiket}]", metin)
        for desen, etiket in desenler:
            metin = desen.sub(etiket, metin)
        sonuc.append(metin)
    return sonuc
