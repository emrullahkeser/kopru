"""Gerçek adaptörlerin model gerektirmeyen kuralları."""

import pytest

from app.ai.gercek import BILGE, CumleGomme, konusmaya_kirp
from app.ai.ortak import AdaptorAyari, AdaptorYuklenemedi
from app.ai.vad import bolum_yap

BOLUMLER = bolum_yap([(1.0, 3.0, 0.9), (5.0, 7.0, 0.9)])


@pytest.mark.parametrize(
    ("kelime", "beklenen"),
    [
        ((3.2, 5.3), (5.0, 5.3)),  # sessizliğe uzayan ilk kelime
        ((1.2, 1.8), (1.2, 1.8)),
        ((3.5, 4.0), (3.5, 4.0)),  # konuşma dışı kelime atılmaz
    ],
)
def test_kelime_konusma_araligina_kirpilir(kelime, beklenen):
    assert konusmaya_kirp(*kelime, BOLUMLER) == beklenen


@pytest.mark.parametrize("dosyalar", [{}, {"modeling_llama_bidirect.py": "print(1)"}])
def test_bilge_onaylanmamis_kodla_yuklenmez(tmp_path, dosyalar):
    klasor = tmp_path / "bilge_embedding_1b"
    klasor.mkdir()
    for ad, icerik in dosyalar.items():
        (klasor / ad).write_text(icerik, "utf-8")
    with pytest.raises(AdaptorYuklenemedi, match="onaylanan sürüm değil"):
        CumleGomme(AdaptorAyari("gercek", BILGE, model_dizini=str(tmp_path)))


def test_taninmayan_model_adi_reddedilir(tmp_path):
    with pytest.raises(AdaptorYuklenemedi, match="bulunamadı"):
        CumleGomme(AdaptorAyari("gercek", "../baska", model_dizini=str(tmp_path)))
