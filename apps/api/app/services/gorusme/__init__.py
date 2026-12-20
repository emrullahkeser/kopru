"""Görüşme hattı (docs/04 3): ses -> döküm -> acil kural -> maske -> sinyaller -> kart.

İstek içinde, sırayla çalışır. Ses ve ham döküm diske yazılmaz. Acil uyarı, sonraki adımlar
(maskeleme, akustik analiz, kart) hata verse de kaybolmasın diye önce ve ayrı işlemle kaydedilir.
"""

from __future__ import annotations

import json
import logging
import secrets
import threading
from dataclasses import dataclass

from sqlmodel import Session, select

from app.ai.duygu import AkustikBolum, hece_say
from app.ai.hizalama import DokumBolumu, dokum_bolumleri
from app.ai.mock_veri import gorusme_coz, imza_coz
from app.ai.ortak import AdaptorYuklenemedi, Ses
from app.config import ayarlar
from app.db import yazma_islemi
from app.guvenlik import alan_coz, coz, sifrele
from app.hatalar import ApiHatasi, HataKodu
from app.models import (
    AnahtarAmaci,
    AnahtarDurumu,
    Gorusme,
    GorusmeDurumu,
    Kart,
    KasaAnahtar,
    Kullanici,
    Ogrenci,
    ReferansCizgisi,
    ReferansDurumu,
    RizaTuru,
    Segment,
)
from app.models.ortak import simdi
from app.services import acil
from app.services.acil import vaka
from app.services.gorusme.model_seti import Modeller, modeller
from app.services.gorusme.ses import coz as sesi_coz
from app.services.maskeleme import maskele
from app.services.riza import riza_ozeti
from app.services.sinyal import rubric_v1

log = logging.getLogger("kopru.gorusme")
# GPU ve model nesneleri paylaşılır; kayıtlar birer birer işlenir.
_kilit = threading.Lock()
_REFERANS_EN_COK = 60


@dataclass(frozen=True, slots=True)
class _Baglam:
    ogrenci_adi: str
    rehber_adi: str
    akustik: bool


def _rizali(vt: Session, ogrenci: Ogrenci, tur: RizaTuru) -> bool:
    return next(r.gecerli for r in riza_ozeti(vt, ogrenci) if r.tur is tur)


def _akustik_anahtari(vt: Session, ogrenci_id: int) -> bytes:
    """Öğrencinin `akustik` veri anahtarı; yoksa üretilir. Ana anahtarla sarılı saklanır."""
    kosul = (
        KasaAnahtar.ogrenci_id == ogrenci_id,
        KasaAnahtar.amac == AnahtarAmaci.AKUSTIK,
        KasaAnahtar.durum == AnahtarDurumu.AKTIF,
    )
    baglam = f"kasa_anahtar.dek:{ogrenci_id}:akustik"
    if kayit := vt.exec(select(KasaAnahtar).where(*kosul)).first():
        return coz(ayarlar().kasa_anahtari, kayit.dek_sarili, baglam)
    dek = secrets.token_bytes(32)
    sarili = sifrele(ayarlar().kasa_anahtari, dek, baglam)
    vt.add(KasaAnahtar(ogrenci_id=ogrenci_id, amac=AnahtarAmaci.AKUSTIK, dek_sarili=sarili))
    return dek


def _referansi_guncelle(ogrenci_id: int, yeni: list[list[float]]) -> list[list[float]]:
    """Nötr açılış değerlerini öğrencinin referansına ekler ve bütün listeyi döndürür."""
    baglam = f"referans_cizgisi.istatistikler:{ogrenci_id}"
    with yazma_islemi() as vt:
        dek = _akustik_anahtari(vt, ogrenci_id)
        kayit = vt.exec(select(ReferansCizgisi).where(ReferansCizgisi.ogrenci_id == ogrenci_id)).first()
        degerler = json.loads(coz(dek, kayit.istatistikler_sifreli, baglam)) if kayit else []
        degerler = (degerler + yeni)[-_REFERANS_EN_COK:]
        toplam = sum(d[0] for d in degerler)
        sifreli = sifrele(dek, json.dumps(degerler).encode(), baglam)
        kayit = kayit or ReferansCizgisi(ogrenci_id=ogrenci_id, istatistikler_sifreli=sifreli)
        kayit.istatistikler_sifreli = sifreli
        kayit.toplam_saniye = round(toplam, 1)
        kayit.durum = (
            ReferansDurumu.HAZIR if toplam >= ayarlar().kalibrasyon_min_saniye else ReferansDurumu.YETERSIZ
        )
        kayit.guncelleme = simdi()
        vt.add(kayit)
    return degerler


def _dokum(m: Modeller, ses: Ses, akustik: bool, notr_bitis: float) -> tuple[DokumBolumu, ...]:
    vad = m.vad.bol(ses)
    konusmaci = m.ayirici.ayir(ses, vad.bolumler)
    stt = m.stt.cevir(ses, vad.bolumler)
    return dokum_bolumleri(vad, konusmaci, stt, duraksama_olc=akustik, notr_acilis_bitis_sn=notr_bitis)


def _acil_kaydet(gorusme_id: int, dokum: tuple[DokumBolumu, ...], m: Modeller) -> acil.Sonuc:
    """Acil kural ham metinde çalışır; bölümler metinsiz, uyarılar hemen kaydedilir."""
    sonuc = acil.tara([acil.Bolum(d.sira, d.konusmaci, d.konusmaci_guven, d.metin) for d in dokum])
    with yazma_islemi() as vt:
        gorusme = vt.get(Gorusme, gorusme_id)
        for d in dokum:
            vt.add(
                Segment(
                    gorusme_id=gorusme_id, sira=d.sira, konusmaci=d.konusmaci, baslangic=d.baslangic, bitis=d.bitis,
                    stt_guven=d.stt_guven, duraksama_oncesi_sn=d.duraksama_oncesi_sn, notr_acilis=d.notr_acilis,
                    surumler_json={"stt": m.stt.model_surumu, "konusmaci": m.ayirici.model_surumu, "acil": acil.SURUM},
                )
            )
        vaka.uyarilari_yaz(vt, gorusme, sonuc.uyarilar)
    return sonuc


def _akustik(m: Modeller, ses: Ses, dokum: tuple[DokumBolumu, ...], metinler: list[str]) -> dict:
    uygun = [
        (d.sira, AkustikBolum(d.baslangic, d.bitis, "ogrenci", hece_say(metin)))
        for d, metin in zip(dokum, metinler, strict=True)
        if d.konusmaci == "ogrenci" and metin and d.bitis - d.baslangic >= 1.0
    ]
    sinyaller = m.duygu.cozumle(ses, [b for _, b in uygun])
    return {sira: s for (sira, _), s in zip(uygun, sinyaller, strict=True)}


def _isle(gorusme_id: int, ogrenci_id: int, ses: Ses, b: _Baglam, notr_bitis: float) -> None:
    ayar, m = ayarlar(), modeller()
    if m.mock:
        notr_bitis = gorusme_coz(ses).notr_acilis_bitis_sn
    dokum = _dokum(m, ses, b.akustik, notr_bitis)
    acil_sonucu = _acil_kaydet(gorusme_id, dokum, m)

    bilinen = {ad: etiket for tam, etiket in ((b.ogrenci_adi, "OGRENCI"), (b.rehber_adi, "REHBER")) for ad in (tam, *tam.split())}
    metinler = maskele([d.metin for d in dokum], m.ner, bilinen)
    with yazma_islemi() as vt:
        for s in vt.exec(select(Segment).where(Segment.gorusme_id == gorusme_id)):
            s.metin_maskeli = metinler[s.sira]
            vt.add(s)

    sinyaller = _akustik(m, ses, dokum, metinler) if b.akustik else {}
    referans: list[list[float]] = []
    if b.akustik:
        yeni = [rubric_v1.ozellik(sinyaller[d.sira]) for d in dokum if d.notr_acilis and d.sira in sinyaller]
        referans = _referansi_guncelle(ogrenci_id, yeni)
    kart = rubric_v1.kart_hesapla(
        [
            rubric_v1.KartBolumu(
                d.sira, d.baslangic, d.bitis, d.konusmaci, d.konusmaci_guven, metin, d.stt_guven, sinyaller.get(d.sira)
            )
            for d, metin in zip(dokum, metinler, strict=True)
        ],
        referans,
        m.gomme,
        notr_bitis_sn=notr_bitis,
        akustik_izinli=b.akustik,
        kalibrasyon_min_sn=ayar.kalibrasyon_min_saniye,
        stt_esigi=ayar.stt_guven_esigi,
        duygu_esigi=ayar.duygu_guven_esigi,
        mecaz_sayisi=sum(s.suzen != "olumsuzluk" for s in acil_sonucu.suzulenler),
    )
    with yazma_islemi() as vt:
        vt.add(
            Kart(
                gorusme_id=gorusme_id, rubric_surumu=rubric_v1.SURUM,
                eksen1_json=kart.eksen1, eksen2_json=kart.eksen2, eksen3_json=kart.eksen3,
            )
        )
        gorusme = vt.get(Gorusme, gorusme_id)
        gorusme.durum = GorusmeDurumu.HAZIR
        vt.add(gorusme)


def yukle(vt: Session, rehber: Kullanici, ogrenci: Ogrenci, veri: bytes, notr_bitis: float) -> int:
    """Kaydı işler ve görüşme numarasını döndürür. İşleme hatasında görüşme `hata` durumunda kalır."""
    if not _rizali(vt, ogrenci, RizaTuru.SES_KAYDI):
        raise ApiHatasi(HataKodu.RIZA_YOK)
    ses = sesi_coz(veri)
    baglam = _Baglam(
        alan_coz(vt.get(Kullanici, ogrenci.kullanici_id).gorunen_ad_sifreli, "kullanici.gorunen_ad"),
        alan_coz(rehber.gorunen_ad_sifreli, "kullanici.gorunen_ad"),
        ayarlar().akustik_analiz == "acik" and _rizali(vt, ogrenci, RizaTuru.AKUSTIK_ANALIZ),
    )
    ogrenci_id, rehber_id = ogrenci.id, rehber.id
    with _kilit:
        try:
            m = modeller()
        except AdaptorYuklenemedi as hata:
            log.error("Model yüklenemedi: %s", hata)
            raise ApiHatasi(HataKodu.MODEL_HAZIR_DEGIL) from None
        # Mock, tanımadığı seste varsayılan senaryoyu döndürür; gerçek kayda uydurma sonuç yazılmasın.
        if m.mock and imza_coz(ses) is None:
            raise ApiHatasi(HataKodu.DEMO_SESI_DEGIL)
        with yazma_islemi() as yazma:
            gorusme = Gorusme(
                ogrenci_id=ogrenci_id, rehber_id=rehber_id, tarih=simdi(), durum=GorusmeDurumu.ISLENIYOR,
                sure_sn=round(ses.size / 16_000, 1),
            )
            yazma.add(gorusme)
            yazma.flush()
            gorusme_id = gorusme.id
        try:
            _isle(gorusme_id, ogrenci_id, ses, baglam, notr_bitis)
        except Exception as hata:
            # Hata iletisi görüşme metni içerebilir; yalnızca türü yazılır.
            log.error("Görüşme %s işlenemedi: %s", gorusme_id, type(hata).__name__)
            with yazma_islemi() as yazma:
                kayit = yazma.get(Gorusme, gorusme_id)
                kayit.durum = GorusmeDurumu.HATA
                yazma.add(kayit)
    return gorusme_id
