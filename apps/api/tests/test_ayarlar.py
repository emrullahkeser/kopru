"""Yapılandırma: geçersiz ayar uygulamayı durdurur, hata iletisi sır içermez."""

import base64
import re
import traceback
from pathlib import Path

import pytest
from conftest import KOK
from sqlalchemy.engine import make_url

from app.config import AyarHatasi, Ayarlar, ayarlar

SIRLAR = ("JWT_SECRET", "ALAN_SIFRELEME_ANAHTARI", "KASA_ANA_ANAHTAR")
ADAPTORLER = ("vad", "diarization", "stt", "duygu", "gomme", "ner")


def _hata() -> AyarHatasi:
    with pytest.raises(AyarHatasi) as yakalanan:
        ayarlar()
    return yakalanan.value


def _b64(bayt: int) -> str:
    return base64.b64encode(b"\xfb" * bayt).decode()


def test_gecerli_ayarlar_yuklenir(anahtarlar):
    ayar = ayarlar()
    assert ayar.alan_anahtari == base64.b64decode(anahtarlar["ALAN_SIFRELEME_ANAHTARI"])
    assert ayar.kasa_anahtari == base64.b64decode(anahtarlar["KASA_ANA_ANAHTAR"])


@pytest.mark.parametrize("deger", [None, ""], ids=["tanimsiz", "bos"])
@pytest.mark.parametrize("ad", SIRLAR)
def test_eksik_sir_reddedilir(ayar_degistir, ad, deger):
    ayar_degistir(**{ad: deger})
    ileti = str(_hata())
    assert [d for d in SIRLAR if f"- {d}:" in ileti] == [ad]


@pytest.mark.parametrize(
    "deger",
    [
        "bu-base64-degil-ama-yeterince-uzun-bir-metin!",
        _b64(16),
        _b64(31),
        _b64(33),
        _b64(32).rstrip("="),
        _b64(32).replace("+", "-"),
        _b64(32)[:20] + "\n" + _b64(32)[20:],
        "ğüşıöç" * 8,
    ],
    ids=["metin", "16bayt", "31bayt", "33bayt", "dolgusuz", "urlsafe", "satir-sonlu", "ascii-disi"],
)
@pytest.mark.parametrize("ad", SIRLAR[1:])
def test_bicimsiz_anahtar_reddedilir_ve_iletide_gorunmez(ayar_degistir, ad, deger):
    ayar_degistir(**{ad: deger})
    hata = _hata()
    assert ad in str(hata)
    assert deger not in "".join(traceback.format_exception(hata))


@pytest.mark.parametrize("deger", ["kisa-sir", "x" * 31, " " * 40], ids=["kisa", "31", "bosluk"])
def test_kisa_jwt_sirri_reddedilir(ayar_degistir, deger):
    ayar_degistir(JWT_SECRET=deger)
    ileti = str(_hata())
    assert "JWT_SECRET" in ileti
    assert deger not in ileti


@pytest.mark.parametrize(
    ("ad", "kaynak"),
    [
        ("KASA_ANA_ANAHTAR", "ALAN_SIFRELEME_ANAHTARI"),
        ("JWT_SECRET", "ALAN_SIFRELEME_ANAHTARI"),
        ("JWT_SECRET", "KASA_ANA_ANAHTAR"),
    ],
)
def test_ayni_anahtar_iki_is_icin_kullanilamaz(ayar_degistir, anahtarlar, ad, kaynak):
    ayar_degistir(**{ad: anahtarlar[kaynak]})
    ileti = str(_hata())
    assert ad in ileti
    assert anahtarlar[kaynak] not in ileti


@pytest.mark.parametrize(
    "host", ["0.0.0.0", "::", "192.168.1.5", "10.0.0.1", "kopru.example", "127.0.0.1.example.com", "localhost.example"]
)
def test_api_yalnizca_bu_bilgisayari_dinler(ayar_degistir, host):
    ayar_degistir(API_HOST=host)
    assert "API_HOST" in str(_hata())


@pytest.mark.parametrize("host", ["127.0.0.1", "::1", "localhost"])
def test_loopback_kabul_edilir(ayar_degistir, host):
    ayar_degistir(API_HOST=host)
    assert ayarlar().api_host == host


@pytest.mark.parametrize(
    "adres",
    [
        "http://0.0.0.0:11434",
        "http://192.168.1.5:11434",
        "http://127.0.0.1@example.com:11434",
        "http://127.0.0.1.example.com",
        "http://example.com#@127.0.0.1",
        "https://example.com",
        "file:///c:/x",
        "127.0.0.1:11434",
    ],
)
@pytest.mark.parametrize("ad", ["OLLAMA_URL", "API_IC_URL"])
def test_ic_adresler_bilgisayardan_cikmaz(ayar_degistir, ad, adres):
    ayar_degistir(**{ad: adres})
    assert ad in str(_hata())


@pytest.mark.parametrize(
    "adres",
    [
        "postgresql+psycopg://kopru:GizliParola@db.example.com:5432/kopru",
        "postgresql+psycopg://kopru:GizliParola@192.168.1.5/kopru",
        "postgresql+psycopg://kopru:GizliParola@127.0.0.1/kopru?host=db.example.com",
        "postgresql+psycopg://kopru:GizliParola@127.0.0.1/kopru?hostaddr=192.168.1.5",
        "postgresql+psycopg://kopru:GizliParola@/kopru",
        "postgresql://kopru:GizliParola@127.0.0.1/kopru",
        "mysql://kopru:GizliParola@127.0.0.1/kopru",
        "sqlite://",
        "sqlite:///:memory:",
        "sqlite:///file:GizliParola?mode=memory&uri=true",
        "GizliParola",
    ],
)
def test_veritabani_adresi_sinirlidir_ve_parola_sizmaz(ayar_degistir, adres):
    ayar_degistir(DATABASE_URL=adres)
    hata = _hata()
    assert "DATABASE_URL" in str(hata)
    assert "GizliParola" not in "".join(traceback.format_exception(hata))


def test_goreli_yollar_calisma_klasorune_degil_depo_kokune_baglanir(ayar_degistir):
    ayar_degistir(DATABASE_URL="sqlite:///./data/kopru.db", SES_DIZINI="./data/ses", MODEL_DIZINI=None)
    ayar = ayarlar()
    assert Path(make_url(ayar.database_url).database) == KOK / "data" / "kopru.db"
    assert ayar.ses_dizini == KOK / "data" / "ses"
    assert ayar.model_dizini == KOK / "data" / "modeller"


@pytest.mark.parametrize(
    "zincir", ["claude", "claude,yerel", "sablon,claude", "claude,claude,sablon", "gpt,sablon", ","]
)
def test_llm_zinciri_sablonla_bitmeli(ayar_degistir, zincir):
    ayar_degistir(DEMO_MODE="false", LLM_SAGLAYICI_SIRASI=zincir)
    assert "LLM_SAGLAYICI_SIRASI" in str(_hata())


def test_llm_zinciri_kisaltilabilir(ayar_degistir):
    ayar_degistir(DEMO_MODE="false", LLM_SAGLAYICI_SIRASI="yerel, sablon")
    assert ayarlar().llm_saglayici_sirasi == ["yerel", "sablon"]


@pytest.mark.parametrize(
    ("ad", "deger"),
    [
        ("KASA_GEREKCE_MIN_KARAKTER", "19"),
        ("KASA_GEREKCE_MIN_KARAKTER", "0"),
        ("SES_SAKLAMA_GUN", "-1"),
        ("GIRIS_MAKS_HATALI_DENEME", "0"),
        ("JWT_EXPIRE_MINUTES", "0"),
        ("SLA_ACIL_DAKIKA", "0"),
        ("STT_GUVEN_ESIGI", "1.5"),
        ("DUYGU_GUVEN_ESIGI", "-0.1"),
        ("AKUSTIK_ANALIZ", "belki"),
        ("STT_ADAPTOR", "yok"),
        ("CORS_ORIGINS", "*"),
        ("CORS_ORIGINS", "http://localhost:3000,https://*.example.com"),
        ("CORS_ORIGINS", "http://localhost:3000/yol"),
        ("ARAYUZ_DILI", "en"),
    ],
)
def test_sinir_disi_deger_reddedilir(ayar_degistir, ad, deger):
    ayar_degistir(**{ad: deger})
    assert ad in str(_hata())


def test_gerekce_siniri_yirmi_ve_yukseltilebilir(ayar_degistir):
    assert ayarlar().kasa_gerekce_min_karakter == 20
    ayar_degistir(KASA_GEREKCE_MIN_KARAKTER="40")
    assert ayarlar().kasa_gerekce_min_karakter == 40


def test_hata_iletisi_hicbir_siri_icermez(ayar_degistir, anahtarlar):
    """Başka bir alan hatalıyken de geçerli sırlar ileti, zincir veya izde görünmez."""
    ayar_degistir(
        API_HOST="0.0.0.0",
        KASA_GEREKCE_MIN_KARAKTER="3",
        ANTHROPIC_API_KEY="gizli-claude-anahtari",
        HF_TOKEN="gizli-hf-anahtari",
    )
    hata = _hata()
    iz = "".join(traceback.format_exception(hata)) + repr(hata)
    for sir in (*anahtarlar.values(), "gizli-claude-anahtari", "gizli-hf-anahtari"):
        assert sir not in iz
    assert hata.__cause__ is None
    assert hata.__context__ is None


def test_repr_hicbir_siri_icermez(ayar_degistir, anahtarlar):
    ayar_degistir(
        DATABASE_URL="postgresql+psycopg://kopru:GizliParola@127.0.0.1/kopru",
        ANTHROPIC_API_KEY="gizli-claude-anahtari",
        HF_TOKEN="gizli-hf-anahtari",
    )
    ayar = ayarlar()
    assert "GizliParola" in ayar.database_url  # sır gerçekten yüklendi
    for gorunum in (repr(ayar), str(ayar)):
        for sir in (*anahtarlar.values(), "GizliParola", "gizli-claude-anahtari", "gizli-hf-anahtari"):
            assert sir not in gorunum


def _ornek_env() -> dict[str, str]:
    satirlar = (KOK / ".env.example").read_text(encoding="utf-8").splitlines()
    ciftler = [s.split("=", 1) for s in satirlar if s.strip() and not s.lstrip().startswith("#")]
    assert len({ad for ad, _ in ciftler}) == len(ciftler), "yinelenen değişken"
    return dict(ciftler)


def test_ornek_env_ayarlarla_birebir_eslesir():
    assert set(_ornek_env()) == {ad.upper() for ad in Ayarlar.model_fields}


def test_ornek_env_sir_icermez_ve_varsayilanlarla_ayni(ayar_degistir):
    ornek = _ornek_env()
    for ad in (*SIRLAR, "HF_TOKEN", "ANTHROPIC_API_KEY"):
        assert ornek.pop(ad) == "", ad
    anahtara_benzeyen = {ad for ad, deger in ornek.items() if re.fullmatch(r"[A-Za-z0-9+/_=-]{32,}", deger)}
    assert anahtara_benzeyen <= {"DUYGU_MODEL", "NER_MODEL"}  # uzun model adları
    # Bilinçli fark: kodun varsayılanı güvenli, örnek dosya HTTP üzerinden LAN demosu içindir.
    assert ornek.pop("CEREZ_GUVENLI") == "false"
    assert ayarlar().cerez_guvenli is True

    ayar_degistir(DATABASE_URL=None, SES_DIZINI=None, MODEL_DIZINI=None, DEMO_MODE=None)
    varsayilan = ayarlar().model_dump()
    ayar_degistir(**ornek)
    assert ayarlar().model_dump() == varsayilan


@pytest.mark.parametrize("bom", [b"", b"\xef\xbb\xbf"], ids=["utf8", "bomlu"])
def test_env_dosyasi_okunur(ayar_degistir, anahtarlar, tmp_path, bom):
    """PowerShell .env dosyasını BOM ile yazabilir; ilk değişken kaybolmamalı."""
    dosya = tmp_path / "deneme.env"
    dosya.write_bytes(bom + "\n".join(f"{ad}={deger}" for ad, deger in anahtarlar.items()).encode())
    ayar_degistir(**dict.fromkeys(anahtarlar))
    assert Ayarlar(_env_file=dosya).jwt_secret.get_secret_value() == anahtarlar["JWT_SECRET"]


def test_demo_modu_mock_ve_sablon_yapar(ayar_degistir):
    ayar_degistir(
        DEMO_MODE="true",
        LLM_SAGLAYICI_SIRASI="claude,yerel,sablon",
        **{f"{ad.upper()}_ADAPTOR": "gercek" for ad in ADAPTORLER},
    )
    ayar = ayarlar()
    adaptorler = {ad: getattr(ayar, ad) for ad in Ayarlar.model_fields if ad.endswith("_adaptor")}
    assert adaptorler == {f"{ad}_adaptor": "mock" for ad in ADAPTORLER}
    assert ayar.llm_saglayici_sirasi == ["sablon"]


def test_demo_modu_kapaliyken_secimler_korunur(ayar_degistir):
    ayar_degistir(DEMO_MODE=None, STT_ADAPTOR="mock")
    ayar = ayarlar()
    assert ayar.demo_mode is False
    assert (ayar.stt_adaptor, ayar.vad_adaptor) == ("mock", "gercek")
    assert ayar.llm_saglayici_sirasi == ["claude", "yerel", "sablon"]


def test_anahtar_yoksa_hicbir_surec_baslamaz(alt_surec, ayar_degistir, anahtarlar, vt_yolu):
    ayar_degistir(KASA_ANA_ANAHTAR=None)
    moduller = ("app.main", "app.worker", "app.seed")
    surecler = {modul: alt_surec("-m", modul) for modul in moduller}
    for modul, surec in surecler.items():
        cikti, hata = surec.communicate(timeout=60)
        assert surec.returncode == 1, modul
        assert "KASA_ANA_ANAHTAR" in hata
        assert "Traceback" not in hata
        for sir in (anahtarlar["JWT_SECRET"], anahtarlar["ALAN_SIFRELEME_ANAHTARI"]):
            assert sir not in cikti + hata
    assert not vt_yolu.exists()
