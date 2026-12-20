"""Bir senaryoyu Windows'un yerel Türkçe sesiyle okutup gerçek modeller için deneme kaydı üretir.

Kullanım (depo kökünden):
  .venv\\Scripts\\python.exe eval_lab/senaryolar/seslendir.py acil-1 1
  .venv\\Scripts\\python.exe eval_lab/senaryolar/seslendir.py kotulesen-1 3 --yavas-kisik

`--yavas-kisik`, öğrencinin günlük sohbetten sonraki sözlerini yapay olarak yavaşlatır ve kısar; ses tonu
uyarısını gerçek modellerle göstermek içindir.

Ses tamamen sentetiktir: rehber, aynı sesin perdesi düşürülmüş hâlidir. Duygu taşımaz ve gerçek çocuk
konuşması hakkında bir şey söylemez; yalnızca hattın uçtan uca çalıştığını gösterir (ADR-044).
"""

import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

KOK = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(KOK / "apps" / "api"), str(KOK / "eval_lab" / "p0")]

from app.ai.mock_veri import gorusme_al  # noqa: E402
from olcum import _PS  # noqa: E402

HIZ = 16_000
YAVASLATMA, KISMA_DB = 0.65, 10


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ayristirici = argparse.ArgumentParser(description="Senaryoyu yerel TTS ile seslendirir.")
    ayristirici.add_argument("senaryo")
    ayristirici.add_argument("gorusme_no", type=int, nargs="?", default=1)
    ayristirici.add_argument("--yavas-kisik", action="store_true")
    secim = ayristirici.parse_args()
    gorusme = gorusme_al(secim.senaryo, secim.gorusme_no)

    with tempfile.TemporaryDirectory() as gecici:
        yollar = [Path(gecici) / f"{i}.wav" for i in range(len(gorusme.replikalar))]
        istek = {"tr": [{"metin": r.metin, "yol": str(y)} for r, y in zip(gorusme.replikalar, yollar)], "diger": []}
        liste = Path(gecici) / "tts.json"
        liste.write_text(json.dumps(istek, ensure_ascii=False), "utf-8")
        kod = base64.b64encode(_PS.encode("utf-16-le")).decode()
        subprocess.run(
            ["powershell.exe", "-NoProfile", "-EncodedCommand", kod], env={**os.environ, "P0_TTS_IS": str(liste)}, check=True
        )
        parcalar, an, acilis = [], 0, 0
        for r, yol in zip(gorusme.replikalar, yollar):
            x, _ = librosa.load(yol, sr=HIZ, mono=True)
            if r.konusmaci == "rehber":
                x = librosa.effects.pitch_shift(x, sr=HIZ, n_steps=-5)
            elif secim.yavas_kisik and r.bitis > gorusme.notr_acilis_bitis_sn:
                x = librosa.effects.time_stretch(x, rate=YAVASLATMA) * 10 ** (-KISMA_DB / 20)
            parcalar += [x, np.zeros(int(0.7 * HIZ))]
            an += len(x) + int(0.7 * HIZ)
            if r.bitis <= gorusme.notr_acilis_bitis_sn:
                acilis = an
    hedef = KOK / "data" / "demo-sesler" / f"gercek_{secim.senaryo}_{secim.gorusme_no}.wav"
    hedef.parent.mkdir(parents=True, exist_ok=True)
    sf.write(hedef, np.concatenate(parcalar), HIZ, subtype="PCM_16")
    print(f"{hedef}: {an / HIZ:.0f} sn, günlük sohbet bölümü {acilis / HIZ:.0f} sn")


if __name__ == "__main__":
    main()
