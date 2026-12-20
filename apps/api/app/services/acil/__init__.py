"""Acil durum kural motoru. Kuralların kesin anlamı: sozluk/README.md (bölüm numaraları ona aittir).

Girdi ham metindir; çıktıda metin yoktur, yalnızca kural kodu ve bölüm sırası bulunur.
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path

SURUM = "acil_v1"
KONUSMACI_NOTU = "Konuşmacıyı kontrol edin"
REHBER_NOTU = "Konuşmacıyı kontrol edin; rehberin sorusu olabilir"
KONUSMACI_GUVEN_ESIGI = 0.5
_SINIR_KELIME = 8
_VERI = Path(__file__).parent / "sozluk" / "v1"
_ESITLIK = {"ö": "[öo]", "ü": "[üu]", "ı": "[ıi]", "i": "[iı]", "ş": "[şs]", "ç": "[çc]", "ğ": "[ğg]"}


@dataclass(frozen=True, slots=True)
class Bolum:
    sira: int
    konusmaci: str
    konusmaci_guven: float
    metin: str


@dataclass(frozen=True, slots=True)
class Uyari:
    kural_kodu: str
    kategori: str
    sira: int
    notu: str | None


@dataclass(frozen=True, slots=True)
class Suzulen:
    kural_kodu: str
    suzen: str
    sira: int


@dataclass(frozen=True, slots=True)
class Sonuc:
    uyarilar: tuple[Uyari, ...]
    suzulenler: tuple[Suzulen, ...]


@dataclass(frozen=True, slots=True)
class _Kelime:
    metin: str
    cumle: int


# --- Kalıp dili (README 2 ve 3) ---


def _sadelestir(metin: str) -> str:
    metin = unicodedata.normalize("NFC", metin).replace("İ", "i").replace("I", "ı").lower()
    return metin.translate(str.maketrans({"â": "a", "î": "i", "û": "u", "'": None, "’": None, "‘": None}))


def _kelime_deseni(kelime: str, *, tam_harf: bool = False) -> str:
    izin = "ıi" if tam_harf else _ESITLIK
    return "".join(_ESITLIK[h] if h in izin else re.escape(h) for h in kelime)


@dataclass(frozen=True, slots=True)
class _Oge:
    """Kelime ögesi: tek kelimelik desen ve ardışık kelime desenleri. `bosluk` doluysa ~N ögesidir."""

    tek: re.Pattern[str] | None = None
    coklu: tuple[tuple[re.Pattern[str], ...], ...] = ()
    bosluk: int = 0
    istege_bagli: bool = False

    def uzunluklar(self, kelimeler: Sequence[_Kelime], konum: int) -> Iterator[int]:
        if self.tek and konum < len(kelimeler) and self.tek.fullmatch(kelimeler[konum].metin):
            yield 1
        for parcalar in self.coklu:
            if konum + len(parcalar) <= len(kelimeler) and all(
                p.fullmatch(kelimeler[konum + i].metin) for i, p in enumerate(parcalar)
            ):
                yield len(parcalar)


def _oge_derle(oge: str, kumeler: dict[str, str]) -> _Oge:
    if oge.startswith("~"):
        return _Oge(bosluk=int(oge[1:]))
    istege_bagli = oge.endswith("?")
    tekler, coklu = [], []
    for secenek in oge.removesuffix("?").split("|"):
        for s in kumeler[secenek[1:]].split("|") if secenek.startswith("@") else [secenek]:
            tam_harf, onek = s.startswith("!"), s.endswith("*")
            parcalar = [_kelime_deseni(p, tam_harf=tam_harf) for p in _sadelestir(s.strip("!*")).split("+")]
            if onek:
                parcalar[-1] += r"\w*"
            tekler.append("".join(parcalar))
            if len(parcalar) > 1:
                coklu.append(tuple(re.compile(p) for p in parcalar))
    return _Oge(re.compile("|".join(tekler)), tuple(coklu), istege_bagli=istege_bagli)


def _derle(kalip: str, kumeler: dict[str, str]) -> tuple[_Oge, ...]:
    return tuple(_oge_derle(o, kumeler) for o in kalip.split())


def _eslesmeler(ogeler: tuple[_Oge, ...], kelimeler: Sequence[_Kelime]) -> set[tuple[int, int]]:
    """Bütün (ilk, son) kelime eşleşmeleri. Konum kümesi ilerletilir; geri izleme yoktur."""
    sonuc = set()
    for bas in range(len(kelimeler)):
        konumlar = {bas}
        for oge in ogeler:
            if oge.bosluk:
                konumlar = {p + n for p in konumlar for n in range(oge.bosluk + 1) if p + n < len(kelimeler)}
                continue
            yeni = {p + n for p in konumlar for n in oge.uzunluklar(kelimeler, p)}
            konumlar = yeni | konumlar if oge.istege_bagli else yeni
            if not konumlar:
                break
        sonuc |= {(bas, p - 1) for p in konumlar if p > bas}
    return sonuc


# --- Sözlük ---


@dataclass(frozen=True, slots=True)
class _Kural:
    kod: str
    kategori: str
    ogeler: tuple[_Oge, ...]
    olumsuzluk: bool
    rehber_bolumunde: bool


@dataclass(frozen=True, slots=True)
class _Mecaz:
    kod: str
    ogeler: tuple[_Oge, ...]
    suzebilir: frozenset[str]
    yazili: frozenset[str]  # kalıpta harfi harfine geçen kelimeler


@dataclass(frozen=True, slots=True)
class _Sozluk:
    kurallar: tuple[_Kural, ...]
    kapsar: dict[str, list[str]]
    olumsuzlayicilar: tuple[tuple[_Oge, ...], ...]
    kopru: _Oge
    en_cok_kopru: int
    ayni_cumlede: _Oge
    hemen_sonra: _Oge
    mecazlar: tuple[_Mecaz, ...]
    mecaz_bozucular: _Oge
    kisiler: _Oge
    duzeltme: tuple[tuple[re.Pattern[str], str], ...]
    yaklasik: tuple[str, ...]
    yaklasik_haric: _Oge


@lru_cache(maxsize=1)
def _sozluk() -> _Sozluk:
    k, o, m, y = (
        json.loads((_VERI / f"{ad}.json").read_text(encoding="utf-8"))
        for ad in ("kaliplar", "olumsuzluk", "mecaz", "yazim")
    )
    if {d["surum"] for d in (k, o, m, y)} != {SURUM}:
        raise RuntimeError("Acil durum sözlüğünün sürümleri tutarsız.")
    return _Sozluk(
        kurallar=tuple(
            _Kural(s["kural_kodu"], s["kategori"], _derle(s["kalip"], k["kumeler"]), s["olumsuzluk"], s["rehber_bolumunde"])
            for s in k["kaliplar"]
        ),
        kapsar=k["kapsar"],
        olumsuzlayicilar=tuple(_derle(s["kalip"], o["kumeler"]) for s in o["olumsuzlayicilar"]),
        kopru=_oge_derle(o["kopru"], {}),
        en_cok_kopru=o["en_cok_kopru"],
        ayni_cumlede=_oge_derle(o["bozucular"]["ayni_cumlede"], {}),
        hemen_sonra=_oge_derle(o["bozucular"]["hemen_sonra"], {}),
        mecazlar=tuple(
            _Mecaz(
                s["kod"],
                _derle(s["kalip"], m["kumeler"]),
                frozenset(s["suzebilir"]),
                frozenset(p.strip("!?") for p in re.split(r"[\s|]+", s["kalip"]) if not p.rstrip("?").endswith("*")),
            )
            for s in m["kayitlar"]
        ),
        mecaz_bozucular=_oge_derle(m["bozucular"], {}),
        kisiler=_oge_derle(f"{k['kumeler']['YAKIN']}|{m['eslesme_ici_bozucular']}", {}),
        duzeltme=tuple((re.compile(_kelime_deseni(a)), d) for a, d in y["duzeltme"].items()),
        yaklasik=tuple(y["yaklasik"]),
        yaklasik_haric=_oge_derle("|".join(y["yaklasik_haric"]), {}),
    )


# --- Metnin hazırlanması (README 1) ---


def _bir_islem_uzak(a: str, b: str) -> bool:
    """En çok bir ekleme, silme, değiştirme veya komşu yer değişmesi."""
    if a == b:
        return True
    if len(a) == len(b):
        fark = [i for i in range(len(a)) if a[i] != b[i]]
        return len(fark) == 1 or (
            len(fark) == 2 and fark[1] == fark[0] + 1 and a[fark[0]] == b[fark[1]] and a[fark[1]] == b[fark[0]]
        )
    kisa, uzun = sorted((a, b), key=len)
    return len(uzun) - len(kisa) == 1 and any(uzun[:i] + uzun[i + 1 :] == kisa for i in range(len(uzun)))


@lru_cache(maxsize=4096)
def _duzelt(kelime: str) -> tuple[str, ...]:
    s = _sozluk()
    kelime = re.sub(r"(.)\1{2,}", r"\1", kelime)
    for desen, deger in s.duzeltme:
        if desen.fullmatch(kelime):
            return tuple(deger.split())
    if not s.yaklasik_haric.tek.fullmatch(kelime):
        for kok in s.yaklasik:
            if kelime[0] == kok[0] and any(
                len(kelime) >= n and _bir_islem_uzak(kelime[:n], kok) for n in (len(kok), len(kok) - 1, len(kok) + 1)
            ):
                return (kok,)
    return (kelime,)


def _kelimelere_ayir(metin: str) -> list[_Kelime]:
    sonuc, cumle = [], 0
    for parca in re.findall(r"[^\W_]+|[.!?…\n]", _sadelestir(metin)):
        if parca in ".!?…\n":
            cumle += 1
        else:
            sonuc += [_Kelime(k, cumle) for k in _duzelt(parca)]
    return sonuc


# --- Süzgeçler (README 4 ve 5) ---


class _Tarama:
    """Tek metin üzerindeki eşleşmeler; süzgeç eşleşmeleri gerektiğinde bir kez hesaplanır."""

    def __init__(self, kelimeler: Sequence[_Kelime]) -> None:
        self.s = _sozluk()
        self.k = kelimeler
        self._olumsuz: set[tuple[int, int]] | None = None
        self._mecaz: list[tuple[_Mecaz, int, int]] | None = None

    def _var(self, oge: _Oge, konum: int) -> bool:
        return any(True for _ in oge.uzunluklar(self.k, konum))

    def _olumsuz_gecerli(self, acil_son: int, son: int) -> bool:
        cumle = self.k[acil_son].cumle
        if self.k[son].cumle != cumle:
            return False
        if any(k.cumle == cumle and self._var(self.s.ayni_cumlede, i) for i, k in enumerate(self.k)):
            return False
        sonraki = son + 1
        return not (
            sonraki < len(self.k) and self.k[sonraki].cumle == cumle and self._var(self.s.hemen_sonra, sonraki)
        )

    def olumsuz(self, bas: int, son: int) -> bool:
        if self._olumsuz is None:
            self._olumsuz = {e for o in self.s.olumsuzlayicilar for e in _eslesmeler(o, self.k)}
        yerinde = [e for b, e in self._olumsuz if e == son and b >= bas]
        if not yerinde:
            ulasilan = sinir = {son + 1}
            while sinir:
                sinir = {p + n for p in sinir for n in self.s.kopru.uzunluklar(self.k, p)} - ulasilan
                sinir = {p for p in sinir if p - son - 1 <= self.s.en_cok_kopru}
                ulasilan = ulasilan | sinir
            yerinde = [e for b, e in self._olumsuz if b in ulasilan]
        return bool(yerinde) and all(self._olumsuz_gecerli(son, e) for e in yerinde)

    def mecaz(self, kod: str, bas: int, son: int) -> str | None:
        if self._mecaz is None:
            self._mecaz = []
            if not any(self._var(self.s.mecaz_bozucular, i) for i in range(len(self.k))):
                self._mecaz = [
                    (m, b, e)
                    for m in self.s.mecazlar
                    for b, e in _eslesmeler(m.ogeler, self.k)
                    if self.k[b].cumle == self.k[e].cumle
                    and not any(
                        self._var(self.s.kisiler, i) and self.k[i].metin not in m.yazili for i in range(b, e + 1)
                    )
                ]
        for m, b, e in self._mecaz:
            if kod in m.suzebilir and b <= bas and son <= e and (kod != "KZ-01" or m.kod == "MZ-06"):
                return m.kod
        return None

    def calistir(self, sinir: int | None = None) -> tuple[dict[str, _Kural], dict[str, str]]:
        """(uyarı veren kurallar, süzülenler). `sinir` verilirse yalnızca onu aşan eşleşmeler sayılır."""
        uyari: dict[str, _Kural] = {}
        suzulen: dict[str, str] = {}
        for kural in self.s.kurallar:
            for bas, son in _eslesmeler(kural.ogeler, self.k):
                if sinir is not None and not bas < sinir <= son:
                    continue
                if kural.olumsuzluk and self.olumsuz(bas, son):
                    suzulen[kural.kod] = "olumsuzluk"
                elif kod := self.mecaz(kural.kod, bas, son):
                    suzulen[kural.kod] = kod
                elif kural.kod not in uyari or kural.rehber_bolumunde:
                    uyari[kural.kod] = kural
        for ust, altlar in self.s.kapsar.items():
            if ust in uyari:
                for alt in altlar:
                    uyari.pop(alt, None)
        return uyari, {k: v for k, v in suzulen.items() if k not in uyari}


# --- Dış arayüz (README 6) ---


def _not(kural: _Kural, bolumler: Sequence[Bolum]) -> str | None:
    if not kural.rehber_bolumunde and any(b.konusmaci == "rehber" for b in bolumler):
        return REHBER_NOTU
    if any(b.konusmaci != "ogrenci" or b.konusmaci_guven < KONUSMACI_GUVEN_ESIGI for b in bolumler):
        return KONUSMACI_NOTU
    return None


def _ciftler(bolumler: Sequence[Bolum], kelimeler: Sequence[list[_Kelime]]) -> Iterator[tuple[int, int]]:
    for i in range(len(bolumler) - 1):
        yield i, i + 1
        if (
            i + 2 < len(bolumler)
            and bolumler[i].konusmaci == bolumler[i + 2].konusmaci
            and len(kelimeler[i + 1]) <= 2
        ):
            yield i, i + 2


def _birlestir(a: list[_Kelime], b: list[_Kelime]) -> tuple[list[_Kelime], int]:
    """Sınırdaki kelimeler; bölüm sınırı cümle sınırı sayılmaz."""
    a, b = a[-_SINIR_KELIME:], b[:_SINIR_KELIME]
    if not a or not b:
        return [], 0
    kayma = a[-1].cumle - b[0].cumle
    return a + [replace(k, cumle=k.cumle + kayma) for k in b], len(a)


def tara(bolumler: Sequence[Bolum]) -> Sonuc:
    """Bütün bölümleri, konuşmacı ayrımı yapmadan tarar (ADR-046 e)."""
    kelimeler = [_kelimelere_ayir(b.metin) for b in bolumler]
    uyarilar: dict[tuple[int, str], Uyari] = {}
    suzulenler: dict[tuple[int, str], Suzulen] = {}

    def isle(tarama: _Tarama, ilgili: Sequence[Bolum], sinir: int | None = None) -> None:
        sira = ilgili[0].sira
        uyari, suzulen = tarama.calistir(sinir)
        for kod, kural in uyari.items():
            uyarilar.setdefault((sira, kod), Uyari(kod, kural.kategori, sira, _not(kural, ilgili)))
        for kod, suzen in suzulen.items():
            suzulenler.setdefault((sira, kod), Suzulen(kod, suzen, sira))

    for bolum, k in zip(bolumler, kelimeler, strict=True):
        isle(_Tarama(k), [bolum])
    for i, j in _ciftler(bolumler, kelimeler):
        birlesik, sinir = _birlestir(kelimeler[i], kelimeler[j])
        if birlesik:
            isle(_Tarama(birlesik), [bolumler[i], bolumler[j]], sinir)
    return Sonuc(
        tuple(uyarilar[a] for a in sorted(uyarilar)),
        tuple(suzulenler[a] for a in sorted(suzulenler) if a not in uyarilar),
    )


def kategori_bul(kural_kodu: str) -> str:
    return next(k.kategori for k in _sozluk().kurallar if k.kod == kural_kodu)
