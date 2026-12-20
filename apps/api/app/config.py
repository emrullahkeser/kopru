"""Uygulama ayarları: depo kökündeki .env dosyası ve ortam değişkenleri."""

import base64
import binascii
from functools import lru_cache
from ipaddress import ip_address
from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, ValidationError, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

KOK = Path(__file__).resolve().parents[3]

AdaptorModu = Literal["gercek", "mock"]
LlmKatmani = Literal["claude", "yerel", "sablon"]
Oran = Annotated[float, Field(ge=0, le=1)]

_ADAPTORLER = (
    "vad_adaptor",
    "diarization_adaptor",
    "stt_adaptor",
    "duygu_adaptor",
    "gomme_adaptor",
    "ner_adaptor",
)


class AyarHatasi(RuntimeError):
    """Geçersiz yapılandırma. İletisi yalnızca değişken adı ve kural içerir, değer içermez."""


def _yerel_mi(host: str | None) -> bool:
    if host == "localhost":
        return True
    try:
        return ip_address(host or "").is_loopback
    except ValueError:
        return False


def _anahtar_coz(deger: SecretStr) -> bytes:
    return base64.b64decode(deger.get_secret_value(), validate=True)


class Ayarlar(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=KOK / ".env",
        env_file_encoding="utf-8-sig",
        env_ignore_empty=True,
        extra="ignore",
        hide_input_in_errors=True,
    )

    # PostgreSQL adresi parola içerebilir; repr'de görünmez.
    database_url: str = Field(default="sqlite:///./data/kopru.db", repr=False)

    jwt_secret: SecretStr
    jwt_expire_minutes: int = Field(default=60, ge=1)
    oturum_maks_saat: int = Field(default=10, ge=1)
    # Varsayılan güvenli; HTTP üzerinden LAN demosunda .env ile kapatılır.
    cerez_guvenli: bool = True
    giris_maks_hatali_deneme: int = Field(default=5, ge=1)

    alan_sifreleme_anahtari: SecretStr
    kasa_ana_anahtar: SecretStr
    kasa_gerekce_min_karakter: int = Field(default=20, ge=20)

    ses_dizini: Path = Path("data/ses")
    ses_maks_mb: int = Field(default=100, ge=1)
    ses_saklama_gun: int = Field(default=7, ge=0)
    riza_sonrasi_metin_sil: bool = True

    vad_adaptor: AdaptorModu = "gercek"
    diarization_adaptor: AdaptorModu = "gercek"
    stt_adaptor: AdaptorModu = "gercek"
    duygu_adaptor: AdaptorModu = "gercek"
    gomme_adaptor: AdaptorModu = "gercek"
    ner_adaptor: AdaptorModu = "gercek"
    akustik_analiz: Literal["acik", "kapali"] = "acik"

    whisper_model: str = "large-v3"
    whisper_compute_type: str = "int8_float16"
    whisper_device: Literal["cuda", "cpu"] = "cuda"
    duygu_model: str = "emotion2vec/emotion2vec_plus_large"
    gomme_model: str = "BILGEM-AI/Bilge-embedding-1B"
    gomme_revizyon: str | None = None
    ner_model: str = "saribasmetehan/bert-base-turkish-uncased-ner"
    hf_token: SecretStr | None = None
    model_dizini: Path = Path("data/modeller")
    model_sicak_tut: bool = True

    stt_guven_esigi: Oran = 0.6
    duygu_guven_esigi: Oran = 0.6
    kalibrasyon_min_saniye: float = Field(default=30, gt=0)
    referans_min_sapma: float = Field(default=0.05, gt=0)

    sla_acil_dakika: int = Field(default=15, ge=1)
    sla_oncelikli_saat: int = Field(default=48, ge=1)

    anthropic_api_key: SecretStr | None = None
    llm_model: str = "claude-opus-5-5"
    llm_timeout_seconds: float = Field(default=8, gt=0)
    llm_saglayici_sirasi: Annotated[list[LlmKatmani], NoDecode] = ["claude", "yerel", "sablon"]

    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str | None = None
    yerel_llm_timeout_seconds: float = Field(default=20, gt=0)

    demo_mode: bool = False

    api_host: str = "127.0.0.1"
    api_port: int = Field(default=8000, ge=1, le=65535)
    cors_origins: Annotated[list[str], NoDecode] = ["http://localhost:3000"]
    api_ic_url: str = "http://127.0.0.1:8000"
    arayuz_dili: Literal["tr"] = "tr"

    @field_validator("cors_origins", "llm_saglayici_sirasi", mode="before")
    @classmethod
    def _virgulle_ayir(cls, deger: object) -> object:
        if isinstance(deger, str):
            return [parca.strip() for parca in deger.split(",") if parca.strip()]
        return deger

    @field_validator("cors_origins")
    @classmethod
    def _cors_dar(cls, deger: list[str]) -> list[str]:
        for kaynak in deger:
            parca = urlsplit(kaynak)
            tam = f"{parca.scheme}://{parca.netloc}"
            if parca.scheme not in ("http", "https") or not parca.netloc or kaynak != tam or "*" in kaynak:
                raise ValueError("her kaynak http://sunucu:port biçiminde olmalı; yıldız ve yol kabul edilmez")
        return deger

    @field_validator("llm_saglayici_sirasi")
    @classmethod
    def _sablonla_biter(cls, deger: list[str]) -> list[str]:
        if not deger or deger[-1] != "sablon" or len(set(deger)) != len(deger):
            raise ValueError("zincir tekrarsız olmalı ve sablon ile bitmeli")
        return deger

    @field_validator("jwt_secret")
    @classmethod
    def _jwt_uzun(cls, deger: SecretStr) -> SecretStr:
        if len(deger.get_secret_value().strip()) < 32:
            raise ValueError("en az 32 karakter olmalı")
        return deger

    @field_validator("alan_sifreleme_anahtari", "kasa_ana_anahtar")
    @classmethod
    def _anahtar_bicimi(cls, deger: SecretStr) -> SecretStr:
        try:
            uzunluk = len(_anahtar_coz(deger))
        except (binascii.Error, ValueError):
            uzunluk = 0
        if uzunluk != 32:
            raise ValueError("base64 ile kodlanmış tam 32 bayt olmalı")
        return deger

    @field_validator("api_host")
    @classmethod
    def _api_yerel(cls, deger: str) -> str:
        if not _yerel_mi(deger):
            raise ValueError("yalnızca bu bilgisayarın adresi olabilir (127.0.0.1)")
        return deger

    @field_validator("ollama_url", "api_ic_url")
    @classmethod
    def _adres_yerel(cls, deger: str) -> str:
        parca = urlsplit(deger)
        if parca.scheme != "http" or not _yerel_mi(parca.hostname):
            raise ValueError("http://127.0.0.1:port biçiminde, yalnızca bu bilgisayarın adresi olabilir")
        return deger.rstrip("/")

    @field_validator("ses_dizini", "model_dizini")
    @classmethod
    def _yolu_koke_bagla(cls, deger: Path) -> Path:
        return (KOK / deger).resolve()

    @field_validator("database_url")
    @classmethod
    def _veritabani(cls, deger: str) -> str:
        try:
            url = make_url(deger)
        except (ArgumentError, ValueError):
            raise ValueError("geçerli bir veritabanı adresi değil") from None
        if url.drivername == "sqlite":
            # API ve işçi ayrı süreçlerdir; bellek içi veritabanını paylaşamazlar.
            if not url.database or url.database == ":memory:" or url.database.startswith("file:"):
                raise ValueError("SQLite için dosya yolu gerekir (sqlite:///./data/kopru.db)")
            url = url.set(database=str((KOK / url.database).resolve()))
        elif url.drivername == "postgresql+psycopg":
            if not _yerel_mi(url.host) or {"host", "hostaddr", "service"} & url.query.keys():
                raise ValueError("PostgreSQL yalnızca 127.0.0.1 üzerinde olabilir")
        else:
            raise ValueError("yalnızca sqlite:/// veya postgresql+psycopg:// desteklenir")
        return url.render_as_string(hide_password=False)

    @model_validator(mode="after")
    def _birlikte_denetle(self) -> "Ayarlar":
        if self.alan_anahtari == self.kasa_anahtari:
            raise ValueError("ALAN_SIFRELEME_ANAHTARI ve KASA_ANA_ANAHTAR farklı anahtarlar olmalı")
        if self.jwt_secret.get_secret_value() in (
            self.alan_sifreleme_anahtari.get_secret_value(),
            self.kasa_ana_anahtar.get_secret_value(),
        ):
            raise ValueError("JWT_SECRET, şifreleme anahtarlarıyla aynı olamaz")
        if self.demo_mode:
            for ad in _ADAPTORLER:
                setattr(self, ad, "mock")
            self.llm_saglayici_sirasi = ["sablon"]
        return self

    @property
    def alan_anahtari(self) -> bytes:
        return _anahtar_coz(self.alan_sifreleme_anahtari)

    @property
    def kasa_anahtari(self) -> bytes:
        return _anahtar_coz(self.kasa_ana_anahtar)


def _hata_satiri(hata: dict) -> str:
    ad = str(hata["loc"][0]).upper() if hata["loc"] else ""
    baglam = hata.get("ctx", {})
    match hata["type"]:
        case "missing":
            ileti = "boş veya tanımsız; .env dosyasına yazın (üretim komutu .env.example içinde)"
        case "value_error":
            ileti = str(baglam["error"])
        case "literal_error":
            ileti = f"geçersiz değer; beklenen: {baglam['expected'].replace(' or ', ' veya ')}"
        case _:
            sinirlar = ", ".join(f"{k}={v}" for k, v in baglam.items() if k in ("ge", "gt", "le", "lt"))
            ileti = "geçersiz değer" + (f" (sınır: {sinirlar})" if sinirlar else "")
    return f"  - {ad}: {ileti}" if ad else f"  - {ileti}"


@lru_cache
def ayarlar() -> Ayarlar:
    try:
        return Ayarlar()
    except ValidationError as hata:
        satirlar = [_hata_satiri(h) for h in hata.errors(include_url=False, include_input=False)]
    # except bloğunun dışında: özgün hata (ve girdisi) zincire eklenmez.
    raise AyarHatasi("Yapılandırma geçersiz, KÖPRÜ başlatılmadı:\n" + "\n".join(satirlar))
