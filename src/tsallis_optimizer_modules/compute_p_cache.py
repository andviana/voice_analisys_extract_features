import csv
import hashlib
import json

import numpy as np

from utils.paths import META_DIR, P_CACHE_DIR
from utils.audio_io import load_wav

from modules.extract_features.tsallis_amplitude_hist import amplitude_histogram_distribution  
from modules.extract_features.tsallis_f0_hist import f0_histogram_distribution  

def _key(wav_path: str, params: dict) -> str:
    h = hashlib.sha256()
    h.update(wav_path.encode("utf-8"))
    h.update(json.dumps(params, sort_keys=True).encode("utf-8"))
    return h.hexdigest()[:24]

def main():
    P_CACHE_DIR.mkdir(parents=True, exist_ok=True)

    manifest = META_DIR / "manifest.csv"
    if not manifest.exists():
        raise FileNotFoundError("manifest.csv não encontrado. Rode build_manifest.py antes.")

    params = {
        "sr": 16000,
        "amp_n_bins": 100,
        "amp_clip_sigma": 5.0,
        "f0_fmin": 75.0,
        "f0_fmax": 300.0,
        "f0_n_bins": 50,
    }

    with open(manifest, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    ok = 0
    for r in rows:
        wav_path = r["wav_path"]
        out = P_CACHE_DIR / f"{_key(wav_path, params)}.npz"
        if out.exists():
            ok += 1
            continue

        y, sr = load_wav(wav_path, target_sr=params["sr"])

        p_amp = amplitude_histogram_distribution(
            y, n_bins=params["amp_n_bins"], clip_sigma=params["amp_clip_sigma"]
        )
        p_f0 = f0_histogram_distribution(
            y, sr=sr,
            fmin_hz=params["f0_fmin"], fmax_hz=params["f0_fmax"], n_bins=params["f0_n_bins"]
        )

        meta = {
            "participant_id": r["participant_id"],
            "group": r["group"],
            "wav_path": wav_path,
            "params": params,
        }

        np.savez_compressed(out, p_amp=p_amp, p_f0=p_f0, meta=json.dumps(meta))
        ok += 1

    print(f"OK - cache ready: {ok}/{len(rows)}")

if __name__ == "__main__":
    main()
