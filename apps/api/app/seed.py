"""Demo verisi: `python -m app.seed --demo`.

Bütün kişiler, görüşmeler ve metinler uydurmadır. Demo parolaları depoda açık
durduğu için betik DEMO_MODE=true veya --demo olmadan çalışmaz. Yeniden
çalıştırılabilir: var olan kullanıcıya ve ona bağlı kayıtlara dokunmaz.
"""

import argparse
import sys
from dataclasses import dataclass
from datetime import timedelta

from sqlmodel import Session, select

from app.config import AyarHatasi, ayarlar
from app.db import tablolari_olustur, yazma_islemi
from app.guvenlik import alan_sifrele, parola_ozetle
from app.models import (
    Gorusme,
    GorusmeDurumu,
    GorusmeTuru,
    Hedef,
    Konusmaci,
    Kullanici,
    Ogrenci,
    Olcek,
    Riza,
    RizaTuru,
    RizaVeren,
    Rol,
    Segment,
    VeliOgrenci,
    YasGrubu,
)
from app.models.ortak import simdi

PAROLALAR = {Rol.REHBER: "kopru-rehber-demo", Rol.OGRENCI: "kopru-ogrenci-demo", Rol.VELI: "kopru-veli-demo"}

REHBERLER = {"rehber1": "Selin Örnek", "rehber2": "Kerem Örnek"}
VELILER = {"veli1": "Nermin Deneme", "veli2": "Tarık Deneme", "veli3": "Hülya Deneme", "veli4": "Orhan Deneme"}

TUM_RIZALAR = tuple(RizaTuru)


@dataclass(frozen=True)
class DemoOgrenci:
    ad: str
    yas_grubu: YasGrubu
    sinif: str
    rehber: str | None
    yedek: str | None
    veli: str | None
    resit_degil: bool = True
    ogrenci_rizasi: tuple[RizaTuru, ...] = ()
    veli_rizasi: tuple[RizaTuru, ...] = ()
    gorusmeli: bool = False


OGRENCILER = {
    # rehber1'in öğrencileri; rehber2 yedektir.
    "ogrenci1": DemoOgrenci(
        "Defne Deneme", YasGrubu.ORTAOKUL, "7-A", "rehber1", "rehber2", "veli1",
        ogrenci_rizasi=TUM_RIZALAR, veli_rizasi=TUM_RIZALAR, gorusmeli=True,
    ),
    "ogrenci2": DemoOgrenci(
        "Mert Deneme", YasGrubu.LISE, "10-B", "rehber1", "rehber2", "veli2",
        ogrenci_rizasi=TUM_RIZALAR, veli_rizasi=TUM_RIZALAR, gorusmeli=True,
    ),
    # Rızasız örnek: ses yükleme 403 olmalı.
    "ogrenci3": DemoOgrenci("Ece Deneme", YasGrubu.LISE, "9-C", "rehber1", "rehber2", "veli3"),
    # Rehbersiz ve velisi henüz onay vermemiş.
    "ogrenci4": DemoOgrenci(
        "Kaan Deneme", YasGrubu.LISE, "11-A", None, None, "veli1",
        ogrenci_rizasi=(RizaTuru.SES_KAYDI,),
    ),
    # Reşit: veli rızası gerekmez. Yedek rehberi yok.
    "ogrenci5": DemoOgrenci(
        "Zeynep Deneme", YasGrubu.UNIVERSITE, "1. sınıf", "rehber1", None, None, resit_degil=False,
        ogrenci_rizasi=TUM_RIZALAR, gorusmeli=True,
    ),
    # rehber2'nin öğrencileri: rehber1 bunları kilitli görür.
    "ogrenci6": DemoOgrenci(
        "Arda Deneme", YasGrubu.ORTAOKUL, "6-B", "rehber2", "rehber1", "veli4",
        ogrenci_rizasi=TUM_RIZALAR, veli_rizasi=TUM_RIZALAR, gorusmeli=True,
    ),
    "ogrenci7": DemoOgrenci("İpek Deneme", YasGrubu.LISE, "12-A", None, None, None, resit_degil=False),
    "ogrenci8": DemoOgrenci(
        "Onur Deneme", YasGrubu.UNIVERSITE, "2. sınıf", "rehber2", "rehber1", None, resit_degil=False,
        ogrenci_rizasi=(RizaTuru.SES_KAYDI, RizaTuru.OLCEK),
    ),
}

# (konuşmacı, başlangıç, bitiş, maskeli metin); sahne kimseye ait değildir.
KALIBRASYON = [
    (Konusmaci.REHBER, 0.0, 3.0, "Dün okuldan sonra ne yaptın?"),
    (Konusmaci.OGRENCI, 4.0, 20.0, "Eve gittim, yemek yedim. Sonra [AKRAN_1] ile parkta biraz top oynadık."),
    (Konusmaci.REHBER, 21.0, 23.5, "En sevdiğin yemek ne?"),
    (Konusmaci.OGRENCI, 24.5, 42.0, "Mantı. Hafta sonları evde hep birlikte yapıyoruz, ben de yardım ediyorum."),
]
GORUSME = [
    (Konusmaci.REHBER, 0.0, 3.0, "Haftan nasıl geçti?"),
    (Konusmaci.OGRENCI, 4.5, 15.0, "İyiydi sayılır. Matematik biraz zorluyor, sınav haftası yoğundu."),
    (Konusmaci.REHBER, 16.0, 19.0, "Arkadaşlarınla aran nasıl?"),
    (Konusmaci.OGRENCI, 21.0, 33.0, "[AKRAN_1] ile iyiyiz. Öğle aralarında bahçede oturuyoruz."),
]

OLCEKLER = [
    {
        "kod": "RDO_LISE",
        "ad": "Riskli Davranışlar Ölçeği (lise formu)",
        "yas_grubu": YasGrubu.LISE,
        "madde_sayisi": 36,
        "kaynak": "Gençtanırım, D. International Journal of Social Science, 25(1) [K95]",
    },
    {
        "kod": "RDO_UNIVERSITE",
        "ad": "Riskli Davranışlar Ölçeği Üniversite Formu",
        "yas_grubu": YasGrubu.UNIVERSITE,
        "madde_sayisi": 60,
        "kaynak": "Gençtanırım, D. (2014). Eğitimde ve Psikolojide Ölçme ve Değerlendirme Dergisi [K94]",
    },
]


def _kullanici(oturum: Session, kullanici_adi: str, ad: str, rol: Rol) -> tuple[Kullanici, bool]:
    var_olan = oturum.exec(select(Kullanici).where(Kullanici.kullanici_adi == kullanici_adi)).first()
    if var_olan:
        return var_olan, False
    yeni = Kullanici(
        kullanici_adi=kullanici_adi,
        parola_ozeti=parola_ozetle(PAROLALAR[rol]),
        rol=rol,
        gorunen_ad_sifreli=alan_sifrele(ad, "kullanici.gorunen_ad"),
    )
    oturum.add(yeni)
    oturum.flush()
    return yeni, True


def _gorusmeler(oturum: Session, ogrenci: Ogrenci) -> None:
    for tur, gun_once, sahne in (
        (GorusmeTuru.KALIBRASYON, 21, KALIBRASYON),
        (GorusmeTuru.NORMAL, 7, GORUSME),
    ):
        normal = tur is GorusmeTuru.NORMAL
        gorusme = Gorusme(
            ogrenci_id=ogrenci.id,
            rehber_id=ogrenci.rehber_id,
            tarih=simdi() - timedelta(days=gun_once),
            tur=tur,
            durum=GorusmeDurumu.HAZIR,
            sure_sn=sahne[-1][2],
            ozet_onayli="Haftanın nasıl geçtiğini ve sınav hazırlığını konuştuk." if normal else None,
        )
        oturum.add(gorusme)
        oturum.flush()
        for sira, (konusmaci, baslangic, bitis, metin) in enumerate(sahne):
            # Ses yok: güven ve duraksama ölçülmedi, boş bırakılır.
            oturum.add(
                Segment(
                    gorusme_id=gorusme.id,
                    sira=sira,
                    konusmaci=konusmaci,
                    baslangic=baslangic,
                    bitis=bitis,
                    metin_maskeli=metin,
                    notr_acilis=not normal,
                    surumler_json={"kaynak": "sentetik_seed"},
                )
            )
    oturum.add(Hedef(ogrenci_id=ogrenci.id, metin="Haftada iki gün çalışma planıma uymak"))


def _ogrenci(oturum: Session, kullanici_adi: str, demo: DemoOgrenci, kimlikler: dict[str, int]) -> bool:
    kullanici, yeni = _kullanici(oturum, kullanici_adi, demo.ad, Rol.OGRENCI)
    if not yeni:
        return False
    ogrenci = Ogrenci(
        kullanici_id=kullanici.id,
        takma_ad=f"OGR-{1000 + int(kullanici_adi.removeprefix('ogrenci'))}",
        yas_grubu=demo.yas_grubu,
        resit_degil=demo.resit_degil,
        sinif=demo.sinif,
        rehber_id=kimlikler[demo.rehber] if demo.rehber else None,
        atama_zamani=simdi() - timedelta(days=30) if demo.rehber else None,
        yedek_rehber_id=kimlikler[demo.yedek] if demo.yedek else None,
    )
    oturum.add(ogrenci)
    oturum.flush()
    for tur in demo.ogrenci_rizasi:
        oturum.add(Riza(ogrenci_id=ogrenci.id, tur=tur, veren=RizaVeren.OGRENCI, veren_id=kullanici.id))
    if demo.veli:
        veli_id = kimlikler[demo.veli]
        oturum.add(VeliOgrenci(veli_id=veli_id, ogrenci_id=ogrenci.id))
        for tur in demo.veli_rizasi:
            oturum.add(Riza(ogrenci_id=ogrenci.id, tur=tur, veren=RizaVeren.VELI, veren_id=veli_id))
    if demo.gorusmeli:
        _gorusmeler(oturum, ogrenci)
    return True


def _olcek(oturum: Session, tanim: dict) -> None:
    if oturum.exec(select(Olcek).where(Olcek.kod == tanim["kod"])).first():
        return
    # Gerçek maddeler ve madde-alt boyut eşlemesi izin gelene kadar yok. Son dört madde,
    # acil yolunu denemek için "intihar_egilimi" alt boyutuna yer tutucu olarak bağlanır.
    sayi = tanim["madde_sayisi"]
    acil = list(range(sayi - 3, sayi + 1))
    oturum.add(
        Olcek(
            **tanim,
            ogrenci_ekran_adi="Kendim hakkında",
            maddeler_json=[{"no": n, "metin": f"Yer tutucu madde {n} (izin bekleniyor)"} for n in range(1, sayi + 1)],
            alt_boyutlar_json=[
                {"kod": "genel", "ad": "Diğer maddeler (yer tutucu)", "maddeler": list(range(1, sayi - 3))},
                {"kod": "intihar_egilimi", "ad": "İntihar eğilimi (yer tutucu)", "maddeler": acil},
            ],
        )
    )


def seed_yukle() -> int:
    """Eksik demo kayıtlarını ekler; eklenen kullanıcı sayısını döndürür."""
    tablolari_olustur()
    eklenen = 0
    with yazma_islemi() as oturum:
        kimlikler = {}
        for rol, kisiler in ((Rol.REHBER, REHBERLER), (Rol.VELI, VELILER)):
            for kullanici_adi, ad in kisiler.items():
                kullanici, yeni = _kullanici(oturum, kullanici_adi, ad, rol)
                kimlikler[kullanici_adi] = kullanici.id
                eklenen += yeni
        for kullanici_adi, demo in OGRENCILER.items():
            eklenen += _ogrenci(oturum, kullanici_adi, demo, kimlikler)
        for tanim in OLCEKLER:
            _olcek(oturum, tanim)
    return eklenen


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    ayristirici = argparse.ArgumentParser(prog="python -m app.seed", description="Uydurma demo verisini yükler.")
    ayristirici.add_argument("--demo", action="store_true", help="DEMO_MODE=false iken demo hesapları oluşturmayı onaylar")
    secim = ayristirici.parse_args()
    try:
        demo_modu = ayarlar().demo_mode
    except AyarHatasi as hata:
        sys.exit(str(hata))
    if not (secim.demo or demo_modu):
        sys.exit("Seed çalışmadı: herkesin bildiği parolalarla demo hesapları açar. Onaylamak için --demo ekleyin.")

    eklenen = seed_yukle()
    print(f"Seed tamam: {eklenen} yeni kullanıcı. Var olan hesaplar ve parolaları değiştirilmedi.")
    print("Demo hesapları (yalnızca uydurma veriyle kullanın):")
    for rol, adlar in ((Rol.REHBER, REHBERLER), (Rol.OGRENCI, OGRENCILER), (Rol.VELI, VELILER)):
        print(f"  {', '.join(adlar)}  parola: {PAROLALAR[rol]}")


if __name__ == "__main__":
    main()
