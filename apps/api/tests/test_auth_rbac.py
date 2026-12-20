"""P1b: giriş, oturum çerezi, deneme sınırları, CSRF, rol ve sahiplik (M2, M3; ADR-040, ADR-046 c; docs/04 5 ve 8)."""

from __future__ import annotations

import re
import threading
from collections.abc import Callable, Iterator

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app import db
from app.hatalar import ApiHatasi, HataKodu
from app.models import DenetimEylemi, DenetimLog, Kullanici, Ogrenci, Oncelik, Vaka, VakaDurumu
from app.seed import PAROLALAR, REHBERLER
from app.models import Rol

KOKEN = {"Origin": "http://localhost:3000"}
JWT = re.compile(r"eyJ[\w-]+\.[\w-]+\.[\w-]+")


# --- Yardımcılar ---


@pytest.fixture
def uygulama_demo(demo_verisi, uygulama):
    return uygulama


@pytest.fixture
def yeni_istemci(uygulama_demo) -> Iterator[Callable[[], TestClient]]:
    """Her çağrı ayrı çerez kavanozlu (ayrı cihaz) istemci döndürür."""
    acik: list[TestClient] = []

    def yap() -> TestClient:
        istemci = TestClient(uygulama_demo, base_url="https://testserver")
        istemci.__enter__()
        acik.append(istemci)
        return istemci

    yield yap
    for istemci in acik:
        istemci.__exit__(None, None, None)


def giris(istemci: TestClient, kullanici_adi: str, parola: str | None = None, **basliklar):
    rol = Rol.REHBER if kullanici_adi.startswith("rehber") else Rol.VELI if kullanici_adi.startswith("veli") else Rol.OGRENCI
    return istemci.post(
        "/auth/giris",
        json={"kullanici_adi": kullanici_adi, "parola": parola if parola is not None else PAROLALAR[rol]},
        headers={**KOKEN, **basliklar},
    )


@pytest.fixture
def oturumlu(yeni_istemci) -> Callable[[str], TestClient]:
    def yap(kullanici_adi: str) -> TestClient:
        istemci = yeni_istemci()
        yanit = giris(istemci, kullanici_adi)
        assert yanit.status_code == 200, yanit.text
        return istemci

    return yap


def ogrenci_no(kullanici_adi: str) -> int:
    with Session(db.motor()) as vt:
        return vt.exec(
            select(Ogrenci.id).join(Kullanici, Ogrenci.kullanici_id == Kullanici.id).where(
                Kullanici.kullanici_adi == kullanici_adi
            )
        ).one()


def kullanici_no(kullanici_adi: str) -> int:
    with Session(db.motor()) as vt:
        return vt.exec(select(Kullanici.id).where(Kullanici.kullanici_adi == kullanici_adi)).one()


def hata_kodu(yanit) -> str:
    return yanit.json()["kod"]


def anahtarlar(deger, yol="") -> Iterator[tuple[str, object]]:
    if isinstance(deger, dict):
        for k, v in deger.items():
            yield f"{yol}.{k}", k
            yield from anahtarlar(v, f"{yol}.{k}")
    elif isinstance(deger, list):
        for i, v in enumerate(deger):
            yield from anahtarlar(v, f"{yol}[{i}]")


# --- Giriş ve parola ---


def test_dogru_parola_ile_giris(yeni_istemci):
    yanit = giris(yeni_istemci(), "rehber1")
    assert yanit.status_code == 200
    govde = yanit.json()
    assert set(govde) == {"ad", "rol", "oturum_bitis", "demo_modu"}
    assert govde["rol"] == "rehber" and govde["ad"] == REHBERLER["rehber1"]


def test_kullanici_adi_bosluk_ve_buyuk_harf_duyarsiz(yeni_istemci):
    assert giris(yeni_istemci(), "  Rehber1 ", PAROLALAR[Rol.REHBER]).status_code == 200


@pytest.mark.parametrize(
    ("kullanici_adi", "parola"),
    [("rehber1", "yanlis-parola"), ("olmayan", "kopru-rehber-demo"), ("rehber1", "kopru-ogrenci-demo")],
    ids=["yanlis-parola", "olmayan-kullanici", "baska-rolun-parolasi"],
)
def test_basarisiz_giris_nedeni_belli_olmaz(yeni_istemci, kullanici_adi, parola):
    yanit = giris(yeni_istemci(), kullanici_adi, parola)
    assert yanit.status_code == 401
    assert hata_kodu(yanit) == "giris_basarisiz"
    assert "kopru_oturum" not in yanit.headers.get("set-cookie", "")


def test_pasif_hesap_giremez_ve_ayni_yaniti_alir(yeni_istemci):
    with db.yazma_islemi() as vt:
        vt.get(Kullanici, kullanici_no("rehber2")).aktif = False
    pasif = giris(yeni_istemci(), "rehber2")
    yanlis = giris(yeni_istemci(), "rehber1", "yanlis")
    assert pasif.status_code == yanlis.status_code == 401
    assert pasif.json() == yanlis.json()


def test_gecersiz_giris_govdesi_parolayi_yansitmaz(yeni_istemci):
    gizli = "GizliParola-913"
    yanit = yeni_istemci().post(
        "/auth/giris", json={"kullanici_adi": "rehber1", "parola": gizli, "fazla": 1}, headers=KOKEN
    )
    assert yanit.status_code == 422 and gizli not in yanit.text


def test_hatali_denemeler_hesabi_gecici_kilitler(yeni_istemci, ayar_degistir):
    ayar_degistir(GIRIS_MAKS_HATALI_DENEME="3")
    saldirgan = yeni_istemci()
    for _ in range(3):
        assert giris(saldirgan, "rehber1", "yanlis").status_code == 401
    # Kilitliyken doğru parola da reddedilir; yanıt farklılaşmaz.
    kilitli = giris(yeni_istemci(), "rehber1")
    assert kilitli.status_code == 401 and hata_kodu(kilitli) == "giris_basarisiz"
    # Başka hesap etkilenmez.
    assert giris(yeni_istemci(), "rehber2").status_code == 200


def test_kilit_suresi_dolunca_acilir(yeni_istemci, ayar_degistir, monkeypatch):
    import time as zaman

    ayar_degistir(GIRIS_MAKS_HATALI_DENEME="2")
    for _ in range(2):
        giris(yeni_istemci(), "rehber1", "yanlis")
    assert giris(yeni_istemci(), "rehber1").status_code == 401
    simdi = zaman.time()
    monkeypatch.setattr(zaman, "time", lambda: simdi + 16 * 60)
    assert giris(yeni_istemci(), "rehber1").status_code == 200


def test_tanidik_cihaz_baskasinin_kilidine_takilmaz(yeni_istemci, ayar_degistir):
    ayar_degistir(GIRIS_MAKS_HATALI_DENEME="3")
    kendi = yeni_istemci()
    assert giris(kendi, "rehber1").status_code == 200
    assert kendi.post("/auth/cikis", headers=KOKEN).status_code == 204
    for _ in range(3):
        giris(yeni_istemci(), "rehber1", "yanlis")
    assert giris(yeni_istemci(), "rehber1").status_code == 401
    assert giris(kendi, "rehber1").status_code == 200


def test_basarili_giris_sayaci_sifirlar(yeni_istemci, ayar_degistir):
    ayar_degistir(GIRIS_MAKS_HATALI_DENEME="3")
    istemci = yeni_istemci()
    for _ in range(2):
        giris(istemci, "rehber1", "yanlis")
    assert giris(yeni_istemci(), "rehber1").status_code == 200
    for _ in range(2):
        giris(yeni_istemci(), "rehber1", "yanlis")
    assert giris(yeni_istemci(), "rehber1").status_code == 200


def test_yeni_cihaz_ortak_siniri_ve_tanidik_cihaz_muafiyeti(yeni_istemci):
    tanidik = yeni_istemci()
    assert giris(tanidik, "rehber1").status_code == 200  # 1. yeni cihaz girişi
    yabanci = yeni_istemci()
    for i in range(59):  # 2.-60.
        yanit = giris(yabanci, f"olmayan{i}", "x")
        assert yanit.status_code == 401, (i, yanit.text)
    asim = giris(yabanci, "rehber2")  # 61. istek: doğru parola bile olsa
    assert asim.status_code == 429 and hata_kodu(asim) == "cok_fazla_deneme"
    assert giris(yeni_istemci(), "veli1").status_code == 429
    # Daha önce girilmiş cihaz ortak sınırdan muaf
    assert giris(tanidik, "rehber1").status_code == 200


# --- Çerez ve jeton ---


def _cerezler(yanit) -> dict[str, str]:
    return {b.split("=", 1)[0]: b for b in yanit.headers.get_list("set-cookie")}


def test_cerez_httponly_samesite_lax_ve_jeton_govdede_yok(yeni_istemci):
    yanit = giris(yeni_istemci(), "rehber1")
    cerezler = _cerezler(yanit)
    assert {"kopru_oturum", "kopru_cihaz"} <= set(cerezler)
    for ad in ("kopru_oturum", "kopru_cihaz"):
        baslik = cerezler[ad].lower()
        assert "httponly" in baslik
        assert "samesite=lax" in baslik
        assert "path=/" in baslik
    assert not JWT.search(yanit.text)
    assert "token" not in yanit.text.lower() and "jeton" not in yanit.text.lower()


def test_cerez_guvenli_varsayilan_ve_kapatilabilir(yeni_istemci, ayar_degistir):
    assert "secure" in _cerezler(giris(yeni_istemci(), "rehber1"))["kopru_oturum"].lower()
    ayar_degistir(CEREZ_GUVENLI="false")
    assert "secure" not in _cerezler(giris(yeni_istemci(), "rehber2"))["kopru_oturum"].lower()


def test_ben_ucu(oturumlu):
    istemci = oturumlu("veli1")
    yanit = istemci.get("/auth/ben")
    assert yanit.status_code == 200
    assert yanit.json()["rol"] == "veli"
    assert not JWT.search(yanit.text)


@pytest.mark.parametrize(
    ("yontem", "yol"),
    [
        ("GET", "/auth/ben"),
        ("GET", "/rehber/ogrenciler"),
        ("GET", "/rehber/ogrenciler/1"),
        ("POST", "/rehber/ogrenciler/1/ustlen"),
        ("POST", "/rehber/ogrenciler/1/birak"),
    ],
)
def test_oturumsuz_401(yeni_istemci, yontem, yol):
    yanit = yeni_istemci().request(yontem, yol, headers=KOKEN)
    assert yanit.status_code == 401 and hata_kodu(yanit) == "oturum_gerekli"


@pytest.mark.parametrize(
    "bozuk",
    ["", "x", "eyJhbGciOiJub25lIn0.eyJzdWIiOiIxIn0."],
    ids=["bos", "rastgele", "alg-none"],
)
def test_bozuk_cerez_401(yeni_istemci, bozuk):
    istemci = yeni_istemci()
    istemci.cookies.set("kopru_oturum", bozuk, domain="testserver")
    assert istemci.get("/auth/ben").status_code == 401


def test_degistirilmis_jeton_401(oturumlu):
    istemci = oturumlu("rehber1")
    jeton = istemci.cookies.get("kopru_oturum")
    bas, govde, imza = jeton.split(".")
    istemci.cookies.clear()
    istemci.cookies.set("kopru_oturum", f"{bas}.{govde}.{'B' if imza[0] == 'A' else 'A'}{imza[1:]}", domain="testserver")
    assert istemci.get("/auth/ben").status_code == 401


def test_cihaz_cerezi_oturum_yerine_gecmez(oturumlu, yeni_istemci):
    cihaz = oturumlu("rehber1").cookies.get("kopru_cihaz")
    baska = yeni_istemci()
    baska.cookies.set("kopru_oturum", cihaz, domain="testserver")
    assert baska.get("/auth/ben").status_code == 401


def test_cikis_butun_oturumlari_kapatir(oturumlu, yeni_istemci):
    a, b = oturumlu("rehber1"), oturumlu("rehber1")
    eski = a.cookies.get("kopru_oturum")
    assert a.post("/auth/cikis", headers=KOKEN).status_code == 204
    assert a.get("/auth/ben").status_code == 401
    assert b.get("/auth/ben").status_code == 401
    c = yeni_istemci()
    c.cookies.set("kopru_oturum", eski, domain="testserver")
    assert c.get("/auth/ben").status_code == 401
    # Yeniden giriş çalışır
    assert giris(a, "rehber1").status_code == 200


def test_oturumsuz_cikis_204(yeni_istemci):
    assert yeni_istemci().post("/auth/cikis", headers=KOKEN).status_code == 204


def test_parola_degisince_eski_oturum_gecersiz(oturumlu):
    from app.guvenlik import parola_ozetle

    istemci = oturumlu("rehber1")
    with db.yazma_islemi() as vt:
        vt.get(Kullanici, kullanici_no("rehber1")).parola_ozeti = parola_ozetle("yeni-parola-123")
    assert istemci.get("/auth/ben").status_code == 401


def test_pasiflesen_hesabin_oturumu_kapanir(oturumlu):
    istemci = oturumlu("rehber1")
    with db.yazma_islemi() as vt:
        vt.get(Kullanici, kullanici_no("rehber1")).aktif = False
    assert istemci.get("/auth/ben").status_code == 401


def test_suresi_dolan_oturum_401(yeni_istemci, monkeypatch):
    """Jeton 61 dakika önce verilmiş gibi üretilir (JWT_EXPIRE_MINUTES=60 varsayılanı)."""
    import time as zaman

    gercek = zaman.time
    istemci = yeni_istemci()
    monkeypatch.setattr(zaman, "time", lambda: gercek() - 61 * 60)
    assert giris(istemci, "rehber1").status_code == 200
    monkeypatch.setattr(zaman, "time", gercek)
    assert istemci.get("/auth/ben").status_code == 401


# --- CSRF / köken ---


def test_kokensiz_post_reddedilir(yeni_istemci):
    istemci = yeni_istemci()
    yanit = istemci.post("/auth/giris", json={"kullanici_adi": "rehber1", "parola": PAROLALAR[Rol.REHBER]})
    assert yanit.status_code == 403 and hata_kodu(yanit) == "kaynak_reddedildi"


@pytest.mark.parametrize(
    "basliklar",
    [
        {"Origin": "http://kotu.example"},
        {"Origin": "null"},
        {"Origin": "http://localhost:3000.kotu.example"},
        {"Sec-Fetch-Site": "cross-site"},
        {"Sec-Fetch-Site": "same-site"},
        {"Origin": "http://kotu.example", "X-Forwarded-Host": "baska.example"},
    ],
    ids=["yabanci", "null", "on-ek", "cross-site", "same-site", "uydurma-forwarded"],
)
def test_yabanci_koken_reddedilir(yeni_istemci, oturumlu, basliklar):
    yanit = yeni_istemci().post(
        "/auth/giris", json={"kullanici_adi": "rehber1", "parola": PAROLALAR[Rol.REHBER]}, headers=basliklar
    )
    assert yanit.status_code == 403 and hata_kodu(yanit) == "kaynak_reddedildi"
    # Oturumu olan rehberin durum değiştiren isteği de reddedilir
    rehber = oturumlu("rehber1")
    no = ogrenci_no("ogrenci4")
    yanit = rehber.post(f"/rehber/ogrenciler/{no}/ustlen", headers=basliklar)
    assert yanit.status_code == 403
    assert rehber.post("/auth/cikis", headers=basliklar).status_code == 403
    assert rehber.get("/auth/ben").status_code == 200  # çıkış gerçekleşmedi


@pytest.mark.parametrize(
    "basliklar",
    [
        {"Origin": "http://localhost:3000"},
        {"Sec-Fetch-Site": "same-origin"},
        {"Origin": "http://192.168.1.20:3000", "X-Forwarded-Host": "192.168.1.20:3000"},
        {"Origin": "https://testserver"},
    ],
    ids=["cors-listesi", "same-origin", "lan-forwarded", "ayni-host"],
)
def test_ayni_kaynak_kabul_edilir(yeni_istemci, basliklar):
    yanit = yeni_istemci().post(
        "/auth/giris", json={"kullanici_adi": "rehber1", "parola": PAROLALAR[Rol.REHBER]}, headers=basliklar
    )
    assert yanit.status_code == 200, yanit.text


# --- Rol ---


@pytest.mark.parametrize("kim", ["ogrenci1", "veli1"])
def test_ogrenci_ve_veli_rehber_uclarina_giremez(oturumlu, kim):
    istemci = oturumlu(kim)
    no = ogrenci_no("ogrenci1")
    for yontem, yol in [
        ("GET", "/rehber/ogrenciler"),
        ("GET", f"/rehber/ogrenciler/{no}"),
        ("POST", f"/rehber/ogrenciler/{ogrenci_no('ogrenci4')}/ustlen"),
        ("POST", f"/rehber/ogrenciler/{no}/birak"),
    ]:
        yanit = istemci.request(yontem, yol, headers=KOKEN)
        assert yanit.status_code == 403, (yol, yanit.status_code)
        assert hata_kodu(yanit) == "yetki_yok"
        assert "Deneme" not in yanit.text
    # Ustlenme gerçekleşmedi
    with Session(db.motor()) as vt:
        assert vt.get(Ogrenci, ogrenci_no("ogrenci4")).rehber_id is None


def test_tanimsiz_yol_kimseye_acik_degil(oturumlu):
    istemci = oturumlu("rehber1")
    assert istemci.get("/yonetim/gizli").status_code in (401, 403, 404)


# --- Öğrenci listesi (ADR-040) ---


def _liste(istemci) -> dict[int, dict]:
    yanit = istemci.get("/rehber/ogrenciler")
    assert yanit.status_code == 200
    return {s["id"]: s for s in yanit.json()}


def test_liste_benim_bos_kilitli(oturumlu):
    liste = _liste(oturumlu("rehber1"))
    beklenen = {
        **{ogrenci_no(f"ogrenci{i}"): "benim" for i in (1, 2, 3, 5)},
        **{ogrenci_no(f"ogrenci{i}"): "bos" for i in (4, 7)},
        **{ogrenci_no(f"ogrenci{i}"): "kilitli" for i in (6, 8)},
    }
    assert {no: s["durum"] for no, s in liste.items()} == beklenen
    liste2 = _liste(oturumlu("rehber2"))
    assert liste2[ogrenci_no("ogrenci6")]["durum"] == "benim"
    assert liste2[ogrenci_no("ogrenci1")]["durum"] == "kilitli"


def test_kilitli_satirda_rehber_bilgisi_yok(oturumlu):
    istemci = oturumlu("rehber1")
    yanit = istemci.get("/rehber/ogrenciler")
    kilitli = [s for s in yanit.json() if s["durum"] == "kilitli"]
    assert kilitli
    rehber2_no = kullanici_no("rehber2")
    for satir in kilitli:
        assert set(satir) == {"id", "ad", "sinif", "durum"}
        for yol, anahtar in anahtarlar(satir):
            assert "rehber" not in anahtar.lower() and "yedek" not in anahtar.lower() and "atama" not in anahtar.lower(), yol
    for yol, anahtar in anahtarlar(yanit.json()):
        assert not re.search(r"rehber|yedek|atama|atanan|sorumlu", anahtar, re.I), yol
    assert REHBERLER["rehber2"] not in yanit.text
    assert "Kerem" not in yanit.text and "rehber2" not in yanit.text
    # Kilitli satırdan rehber numarası da çıkarılamaz: satırda id dışında sayı yok
    for satir in kilitli:
        assert [v for v in satir.values() if isinstance(v, int)] == [satir["id"]]
    assert rehber2_no  # (numara yalnızca karşılaştırma için okundu)


def test_listede_ogrenciye_ozel_hassas_alan_yok(oturumlu):
    yanit = oturumlu("rehber1").get("/rehber/ogrenciler")
    for _, anahtar in anahtarlar(yanit.json()):
        assert anahtar in {"id", "ad", "sinif", "durum"}


# --- Üstlenme ve bırakma ---


def test_ustlenme_ve_kilit(oturumlu):
    r1, r2 = oturumlu("rehber1"), oturumlu("rehber2")
    no = ogrenci_no("ogrenci4")
    assert r1.post(f"/rehber/ogrenciler/{no}/ustlen", headers=KOKEN).status_code == 204
    assert _liste(r1)[no]["durum"] == "benim"
    assert _liste(r2)[no]["durum"] == "kilitli"
    ikinci = r2.post(f"/rehber/ogrenciler/{no}/ustlen", headers=KOKEN)
    assert ikinci.status_code == 409 and hata_kodu(ikinci) == "ogrenci_ustlenilmis"
    assert "Selin" not in ikinci.text
    # Kendi öğrencisini yeniden üstlenmek de 409 (koşullu güncelleme)
    assert r1.post(f"/rehber/ogrenciler/{no}/ustlen", headers=KOKEN).status_code == 409
    with Session(db.motor()) as vt:
        kayitlar = vt.exec(select(DenetimLog).where(DenetimLog.eylem == DenetimEylemi.OGRENCI_USTLENME)).all()
    assert [(k.kisi_id, k.hedef) for k in kayitlar] == [(kullanici_no("rehber1"), f"ogrenci:{no}")]


def test_olmayan_ogrenci_ustlen_404(oturumlu):
    yanit = oturumlu("rehber1").post("/rehber/ogrenciler/999999/ustlen", headers=KOKEN)
    assert yanit.status_code == 404 and hata_kodu(yanit) == "bulunamadi"


@pytest.mark.parametrize("no", ["0", "-1", "abc", str(2**63)])
def test_gecersiz_numara_422(oturumlu, no):
    assert oturumlu("rehber1").get(f"/rehber/ogrenciler/{no}").status_code == 422


def test_ustlenme_yedek_rehberi_kendisi_olamaz(oturumlu):
    """ogrenci7: yedeksiz ve rehbersiz. ogrenci3'ü bırakıp rehber2 üstlenirse yedek (rehber2) boşalır."""
    r1, r2 = oturumlu("rehber1"), oturumlu("rehber2")
    no = ogrenci_no("ogrenci3")
    assert r1.post(f"/rehber/ogrenciler/{no}/birak", headers=KOKEN).status_code == 204
    assert r2.post(f"/rehber/ogrenciler/{no}/ustlen", headers=KOKEN).status_code == 204
    with Session(db.motor()) as vt:
        o = vt.get(Ogrenci, no)
        assert o.rehber_id == kullanici_no("rehber2")
        assert o.yedek_rehber_id != o.rehber_id


def test_eszamanli_iki_ustlenmede_biri_409(oturumlu):
    from app.services import ogrenci_atama

    no = ogrenci_no("ogrenci7")
    rehberler = [kullanici_no("rehber1"), kullanici_no("rehber2")]
    for tur in range(5):
        if tur:
            with db.yazma_islemi() as vt:
                vt.get(Ogrenci, no).rehber_id = None
        engel = threading.Barrier(2)
        sonuc: list[object] = [None, None]

        def calis(i: int) -> None:
            engel.wait()
            try:
                ogrenci_atama.ustlen(rehberler[i], no)
                sonuc[i] = "tamam"
            except ApiHatasi as hata:
                sonuc[i] = hata.kod

        ipler = [threading.Thread(target=calis, args=(i,)) for i in range(2)]
        for ip in ipler:
            ip.start()
        for ip in ipler:
            ip.join(30)
        assert sorted(map(str, sonuc)) == sorted(["tamam", str(HataKodu.OGRENCI_USTLENILMIS)]), sonuc
        with Session(db.motor()) as vt:
            kazanan = rehberler[sonuc.index("tamam")]
            assert vt.get(Ogrenci, no).rehber_id == kazanan


def test_eszamanli_iki_ustlenme_http(oturumlu):
    r1, r2 = oturumlu("rehber1"), oturumlu("rehber2")
    no = ogrenci_no("ogrenci4")
    engel = threading.Barrier(2)
    kodlar: list[int] = [0, 0]

    def calis(i, istemci):
        engel.wait()
        kodlar[i] = istemci.post(f"/rehber/ogrenciler/{no}/ustlen", headers=KOKEN).status_code

    ipler = [threading.Thread(target=calis, args=(i, c)) for i, c in enumerate((r1, r2))]
    for ip in ipler:
        ip.start()
    for ip in ipler:
        ip.join(30)
    assert sorted(kodlar) == [204, 409]


def test_birakma_sonrasi_bos(oturumlu):
    r1, r2 = oturumlu("rehber1"), oturumlu("rehber2")
    no = ogrenci_no("ogrenci3")
    assert r1.post(f"/rehber/ogrenciler/{no}/birak", headers=KOKEN).status_code == 204
    assert _liste(r1)[no]["durum"] == "bos"
    assert _liste(r2)[no]["durum"] == "bos"
    assert r1.get(f"/rehber/ogrenciler/{no}").status_code == 404
    with Session(db.motor()) as vt:
        o = vt.get(Ogrenci, no)
        assert o.rehber_id is None and o.atama_zamani is None
        kayit = vt.exec(select(DenetimLog).where(DenetimLog.eylem == DenetimEylemi.OGRENCI_BIRAKMA)).one()
        assert (kayit.kisi_id, kayit.hedef) == (kullanici_no("rehber1"), f"ogrenci:{no}")


@pytest.mark.parametrize("kim", ["ogrenci6", "ogrenci4", None], ids=["kilitli", "bos", "olmayan"])
def test_baskasinin_ogrencisini_birakamaz_404(oturumlu, kim):
    no = ogrenci_no(kim) if kim else 999999
    yanit = oturumlu("rehber1").post(f"/rehber/ogrenciler/{no}/birak", headers=KOKEN)
    assert yanit.status_code == 404
    if kim == "ogrenci6":
        with Session(db.motor()) as vt:
            assert vt.get(Ogrenci, no).rehber_id == kullanici_no("rehber2")


def _vaka(ogrenci: str, oncelik: Oncelik, durum: VakaDurumu) -> None:
    with db.yazma_islemi() as vt:
        vt.add(Vaka(ogrenci_id=ogrenci_no(ogrenci), oncelik=oncelik, durum=durum))


@pytest.mark.parametrize("durum", [d for d in VakaDurumu if d is not VakaDurumu.KAPANDI])
def test_acik_acil_vakada_birakma_409(oturumlu, durum):
    _vaka("ogrenci1", Oncelik.ACIL, durum)
    r1 = oturumlu("rehber1")
    no = ogrenci_no("ogrenci1")
    yanit = r1.post(f"/rehber/ogrenciler/{no}/birak", headers=KOKEN)
    assert yanit.status_code == 409 and hata_kodu(yanit) == "acil_vaka_acik"
    assert _liste(r1)[no]["durum"] == "benim"  # işlem geri alındı
    with Session(db.motor()) as vt:
        o = vt.get(Ogrenci, no)
        assert o.rehber_id == kullanici_no("rehber1") and o.atama_zamani is not None
        assert not vt.exec(select(DenetimLog).where(DenetimLog.eylem == DenetimEylemi.OGRENCI_BIRAKMA)).all()


@pytest.mark.parametrize(
    ("oncelik", "durum"),
    [(Oncelik.ACIL, VakaDurumu.KAPANDI), (Oncelik.ONCELIKLI, VakaDurumu.YENI), (Oncelik.OLAGAN, VakaDurumu.IZLEMEDE)],
)
def test_kapali_veya_acil_olmayan_vaka_birakmayi_engellemez(oturumlu, oncelik, durum):
    _vaka("ogrenci1", oncelik, durum)
    no = ogrenci_no("ogrenci1")
    assert oturumlu("rehber1").post(f"/rehber/ogrenciler/{no}/birak", headers=KOKEN).status_code == 204


def test_baska_ogrencinin_acil_vakasi_birakmayi_engellemez(oturumlu):
    _vaka("ogrenci2", Oncelik.ACIL, VakaDurumu.YENI)
    no = ogrenci_no("ogrenci1")
    assert oturumlu("rehber1").post(f"/rehber/ogrenciler/{no}/birak", headers=KOKEN).status_code == 204


# --- Detay ---


@pytest.mark.parametrize("kim", ["ogrenci6", "ogrenci8", "ogrenci4", "ogrenci7", None])
def test_atanmamis_rehbere_detay_404(oturumlu, kim):
    """Kilitli, boş ve olmayan öğrenci aynı 404'ü alır: varlık sızmaz."""
    no = ogrenci_no(kim) if kim else 999999
    yanit = oturumlu("rehber1").get(f"/rehber/ogrenciler/{no}")
    assert yanit.status_code == 404
    assert yanit.json() == {"kod": "bulunamadi", "ileti": "Bu kayıt bulunamadı veya size açık değil.", "alanlar": []}
    with Session(db.motor()) as vt:
        assert not vt.exec(select(DenetimLog).where(DenetimLog.eylem == DenetimEylemi.OGRENCI_GORUNTULEME)).all()


def test_detay_ve_denetim_kaydi(oturumlu):
    from app.services import denetim

    r1 = oturumlu("rehber1")
    no = ogrenci_no("ogrenci1")
    yanit = r1.get(f"/rehber/ogrenciler/{no}")
    assert yanit.status_code == 200
    govde = yanit.json()
    assert govde["id"] == no and govde["ad"] == "Defne Deneme"
    assert {"rizalar", "referans", "gorusmeler", "olcekler", "hedefler"} <= set(govde)
    assert govde["gorusmeler"]
    assert REHBERLER["rehber2"] not in yanit.text  # yedek rehber adı yok
    r1.get(f"/rehber/ogrenciler/{no}")
    with Session(db.motor()) as vt:
        kayitlar = vt.exec(
            select(DenetimLog).where(DenetimLog.eylem == DenetimEylemi.OGRENCI_GORUNTULEME).order_by(DenetimLog.id)
        ).all()
        assert [(k.kisi_id, k.hedef) for k in kayitlar] == [(kullanici_no("rehber1"), f"ogrenci:{no}")] * 2
        assert "Defne" not in " ".join(k.hedef for k in kayitlar)
        assert denetim.dogrula(vt, DenetimLog).gecerli


def test_denetim_yazilamazsa_detay_donmez(oturumlu, monkeypatch):
    from app.services import denetim

    r1 = oturumlu("rehber1")

    def bozuk(*_a, **_k):
        raise RuntimeError("denetim yazılamadı")

    monkeypatch.setattr(denetim, "kaydet", bozuk)
    istemci = TestClient(r1.app, base_url="https://testserver", raise_server_exceptions=False)
    istemci.cookies = r1.cookies
    yanit = istemci.get(f"/rehber/ogrenciler/{ogrenci_no('ogrenci1')}")
    assert yanit.status_code == 500
    assert "Defne" not in yanit.text


def test_ustlenince_detay_acilir_birakinca_kapanir(oturumlu):
    r2 = oturumlu("rehber2")
    no = ogrenci_no("ogrenci7")
    assert r2.get(f"/rehber/ogrenciler/{no}").status_code == 404
    assert r2.post(f"/rehber/ogrenciler/{no}/ustlen", headers=KOKEN).status_code == 204
    assert r2.get(f"/rehber/ogrenciler/{no}").status_code == 200
    assert r2.post(f"/rehber/ogrenciler/{no}/birak", headers=KOKEN).status_code == 204
    assert r2.get(f"/rehber/ogrenciler/{no}").status_code == 404


def test_openapi_hata_kodlari_belgelenmis(uygulama):
    yollar = uygulama.openapi()["paths"]
    assert "409" in yollar["/rehber/ogrenciler/{ogrenci_id}/ustlen"]["post"]["responses"]
    assert "acil_vaka_acik" in yollar["/rehber/ogrenciler/{ogrenci_id}/birak"]["post"]["responses"]["409"]["description"]
    assert "429" in yollar["/auth/giris"]["post"]["responses"]
