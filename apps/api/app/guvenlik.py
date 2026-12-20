"""Alan şifreleme (AES-256-GCM) ve parola özeti (Argon2id)."""

import os
import threading

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.config import ayarlar

_SURUM = b"\x01"
_NONCE_BAYT = 12
_ETIKET_BAYT = 16

_parola = PasswordHasher()  # kütüphanenin Argon2id varsayılanları
# Her doğrulama 64 MB bellek kullanır; eşzamanlı giriş denemeleri belleği doldurmasın.
_parola_kapisi = threading.BoundedSemaphore(4)


class SifreCozmeHatasi(Exception):
    """Anahtar, bağlam veya veri uyuşmuyor."""


def sifrele(anahtar: bytes, veri: bytes, baglam: str) -> bytes:
    """Sürüm baytı + nonce + şifreli metin ve etiket.

    `baglam` (ör. "kullanici.gorunen_ad") doğrulanır ama saklanmaz; bir alanın
    şifreli değeri başka bir alana taşınırsa çözülmez.
    """
    nonce = os.urandom(_NONCE_BAYT)
    return _SURUM + nonce + AESGCM(anahtar).encrypt(nonce, veri, _SURUM + baglam.encode())


def coz(anahtar: bytes, paket: bytes, baglam: str) -> bytes:
    if paket[:1] != _SURUM or len(paket) < 1 + _NONCE_BAYT + _ETIKET_BAYT:
        raise SifreCozmeHatasi("Şifreli veri biçimi tanınmıyor.")
    nonce, govde = paket[1 : 1 + _NONCE_BAYT], paket[1 + _NONCE_BAYT :]
    try:
        return AESGCM(anahtar).decrypt(nonce, govde, _SURUM + baglam.encode())
    except InvalidTag:
        raise SifreCozmeHatasi("Şifreli veri çözülemedi.") from None


def alan_sifrele(metin: str, baglam: str) -> bytes:
    return sifrele(ayarlar().alan_anahtari, metin.encode(), baglam)


def alan_coz(paket: bytes, baglam: str) -> str:
    return coz(ayarlar().alan_anahtari, paket, baglam).decode()


def parola_ozetle(parola: str) -> str:
    return _parola.hash(parola)


def parola_dogrula(ozet: str, parola: str) -> bool:
    with _parola_kapisi:
        try:
            return _parola.verify(ozet, parola)
        except (VerificationError, InvalidHashError):
            return False
