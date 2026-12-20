"""Alan şifreleme (AES-256-GCM) ve parola özeti."""

import os

import pytest
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from app.config import ayarlar
from app.guvenlik import SifreCozmeHatasi, alan_coz, alan_sifrele, coz, parola_ozetle, sifrele

BAGLAM = "kullanici.gorunen_ad"


@pytest.mark.parametrize(
    "metin", ["", "a", "İpek Şığ Çöğüroğlu", "uzun metin " * 5000], ids=["bos", "tek", "turkce", "uzun"]
)
def test_gidis_donus(metin):
    assert alan_coz(alan_sifrele(metin, BAGLAM), BAGLAM) == metin


def test_duz_metin_pakette_gorunmez():
    assert b"Defne" not in alan_sifrele("Defne Deneme", BAGLAM)


def test_ayni_metin_farkli_cikti_verir():
    paketler = {alan_sifrele("Defne", BAGLAM) for _ in range(50)}
    assert len(paketler) == 50
    assert len({p[1:13] for p in paketler}) == 50  # nonce tekrarlanmaz


def test_yanlis_anahtarla_cozulmez():
    paket = alan_sifrele("Defne", BAGLAM)
    for anahtar in (os.urandom(32), ayarlar().kasa_anahtari):
        with pytest.raises(SifreCozmeHatasi):
            coz(anahtar, paket, BAGLAM)


@pytest.mark.parametrize("baglam", ["geri_bildirim.not", "kullanici.gorunen_ad ", "", "kullanici"])
def test_baska_alana_tasinan_deger_cozulmez(baglam):
    with pytest.raises(SifreCozmeHatasi):
        alan_coz(alan_sifrele("Defne", BAGLAM), baglam)


def test_her_bayt_korunur():
    """Sürüm, nonce, gövde ve etiketin her baytı; tek bit değişse de çözülmez."""
    anahtar = os.urandom(32)
    paket = sifrele(anahtar, b"0123456789", BAGLAM)
    assert len(paket) == 1 + 12 + 10 + 16
    for yer in range(len(paket)):
        for bit in (0x01, 0x80):
            bozuk = bytearray(paket)
            bozuk[yer] ^= bit
            with pytest.raises(SifreCozmeHatasi):
                coz(anahtar, bytes(bozuk), BAGLAM)


def test_kisaltilan_veya_uzatilan_paket_cozulmez():
    anahtar = os.urandom(32)
    paket = sifrele(anahtar, b"0123456789", BAGLAM)
    for uzunluk in range(len(paket)):
        with pytest.raises(SifreCozmeHatasi):
            coz(anahtar, paket[:uzunluk], BAGLAM)
    with pytest.raises(SifreCozmeHatasi):
        coz(anahtar, paket + b"\x00", BAGLAM)


def test_parola_argon2id_ile_ozetlenir():
    ozet, ikinci = parola_ozetle("parola-123"), parola_ozetle("parola-123")
    assert ozet.startswith("$argon2id$")
    assert "parola-123" not in ozet
    assert ozet != ikinci
    assert PasswordHasher().verify(ozet, "parola-123")
    with pytest.raises(VerifyMismatchError):
        PasswordHasher().verify(ozet, "parola-124")
