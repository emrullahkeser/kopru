"""Veli mesajı: şablon taslak, rehber onayı ve velinin gördüğü mesajlar (docs/04 3.10)."""

from __future__ import annotations

import re
from enum import StrEnum
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from sqlmodel import Session, select

from app.db import yazma_islemi
from app.guvenlik import alan_coz
from app.hatalar import ApiHatasi, HataKodu
from app.models import DenetimEylemi, Kullanici, Ogrenci, TalepDurumu, Uretici, VeliOgrenci, VeliTalebi
from app.services import denetim
from app.services.acil import vaka

# Kayıtta öğrencinin adı yerine durur; gerçek ad yalnızca gösterirken konur.
AD_ETIKETI = "[OGRENCI]"
_YASAK = re.compile(
    r"(?<!\w)(?:yalan|risk|tehlike|teşhis|tanı(?:sı|sına|lı)?(?!\w)|hasta|depresyon|bozukluğ|bozukluk|bağımlı|suçlu|sorunlu|problemli|intihar|ihmalkâr|ihmalkar)"
)
_sablonlar = Environment(
    loader=FileSystemLoader(Path(__file__).parents[2] / "templates"),
    undefined=StrictUndefined,
    autoescape=False,  # düz metin; arayüz metin olarak basar
)


class DestekTuru(StrEnum):
    OKULA_UYUM = "okula_uyum"
    AKRAN_ILISKILERI = "akran_iliskileri"
    DERS_MOTIVASYONU = "ders_motivasyonu"


class OnerilenAdim(StrEnum):
    GORUSMEYE_DAVET = "gorusmeye_davet"
    EVDE_KONUSMA = "evde_konusma"
    OKUL_ETKINLIGI = "okul_etkinligi"


def ilk_ad(vt: Session, ogrenci: Ogrenci) -> str:
    return alan_coz(vt.get(Kullanici, ogrenci.kullanici_id).gorunen_ad_sifreli, "kullanici.gorunen_ad").split()[0]


def _dogrula(metin: str) -> str:
    metin = metin.strip()
    if not 20 <= len(metin) <= 1500 or _YASAK.search(metin.replace("İ", "i").replace("I", "ı").lower()):
        raise ApiHatasi(HataKodu.UYGUNSUZ_IFADE)
    return metin


def _engeli_denetle(vt: Session, ogrenci: Ogrenci) -> None:
    if vaka.acik_vaka(vt, ogrenci.id):
        raise ApiHatasi(HataKodu.ACIL_VAKA_VELI)
    veli = vt.exec(select(VeliOgrenci).where(VeliOgrenci.ogrenci_id == ogrenci.id)).first()
    # Reşit öğrencide öğrencinin izni gerekir (ADR-046 d); izin ekranı gelene kadar kapalıdır.
    if not ogrenci.resit_degil or veli is None:
        raise ApiHatasi(HataKodu.VELI_IZNI_YOK)


def talep_ac(ogrenci_id: int, destek_turu: DestekTuru, adim: OnerilenAdim) -> int:
    with yazma_islemi() as vt:
        ogrenci = vt.get(Ogrenci, ogrenci_id)
        _engeli_denetle(vt, ogrenci)
        taslak = _sablonlar.get_template("veli_mesaji.j2").render(
            ad=AD_ETIKETI, destek_turu=destek_turu.value, onerilen_adim=adim.value
        )
        talep = VeliTalebi(
            ogrenci_id=ogrenci_id,
            girdi_json={"destek_turu": destek_turu.value, "onerilen_adim": adim.value},
            taslak=_dogrula(taslak),
            uretici=Uretici.SABLON,
        )
        vt.add(talep)
        vt.flush()
        return talep.id


def onayla(talep_id: int, rehber_id: int, metin: str) -> None:
    with yazma_islemi() as vt:
        talep = vt.get(VeliTalebi, talep_id)
        ogrenci = vt.get(Ogrenci, talep.ogrenci_id)
        if talep.durum is not TalepDurumu.ONAY_BEKLIYOR:
            raise ApiHatasi(HataKodu.TALEP_KAPANDI)
        _engeli_denetle(vt, ogrenci)
        metin = re.sub(rf"(?<!\w){re.escape(ilk_ad(vt, ogrenci))}(?!\w)", AD_ETIKETI, _dogrula(metin))
        talep.onaylanan_metin, talep.onaylayan_id, talep.durum = metin, rehber_id, TalepDurumu.ONAYLANDI
        vt.add(talep)
        denetim.kaydet(vt, kisi_id=rehber_id, eylem=DenetimEylemi.VELI_MESAJI_ONAYI, hedef=f"veli_talebi:{talep_id}")


def rehberin_talepleri(vt: Session, rehber_id: int) -> list[tuple[VeliTalebi, Ogrenci]]:
    sorgu = select(VeliTalebi, Ogrenci).join(Ogrenci).where(Ogrenci.rehber_id == rehber_id).order_by(VeliTalebi.id.desc())
    return list(vt.exec(sorgu).all())


def velinin_mesajlari(vt: Session, veli_id: int) -> list[tuple[VeliTalebi, Ogrenci]]:
    sorgu = (
        select(VeliTalebi, Ogrenci)
        .join(Ogrenci, VeliTalebi.ogrenci_id == Ogrenci.id)
        .join(VeliOgrenci, VeliOgrenci.ogrenci_id == Ogrenci.id)
        .where(VeliOgrenci.veli_id == veli_id, VeliTalebi.durum == TalepDurumu.ONAYLANDI)
        .order_by(VeliTalebi.id.desc())
    )
    return list(vt.exec(sorgu).all())
