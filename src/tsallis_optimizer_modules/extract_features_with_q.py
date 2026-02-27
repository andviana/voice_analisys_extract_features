import csv
import json

import numpy as np

from utils.paths import P_CACHE_DIR, Q_FOLDS_DIR, FEATURES_DIR
from modules.extract_features.tsallis_amplitude_hist import tsallis_entropy as tsallis_entropy_amp  
from modules.extract_features.tsallis_f0_hist import tsallis_entropy as tsallis_entropy_f0 

def _load_q_final():
    summary = Q_FOLDS_DIR / "summary.json"
    if not summary.exists():
        raise FileNotFoundError("summary.json não encontrado. Rode nested_cv_q_global.py antes.")
    d = json.loads(summary.read_text(encoding="utf-8"))
    return float(d["q_global_final"])

def main():
    FEATURES_DIR.mkdir(parents=True, exist_ok=True)
    q = _load_q_final()
    if not np.isfinite(q):
        raise RuntimeError("q_global_final é NaN. Verifique folds/entradas.")

    out_csv = FEATURES_DIR / "features_tsallis_qglobal.csv"

    rows_out = []
    for npz in P_CACHE_DIR.glob("*.npz"):
        d = np.load(npz, allow_pickle=False)
        meta = json.loads(str(d["meta"]))

        p_amp = d["p_amp"].astype(float)
        p_f0  = d["p_f0"].astype(float)

        sq_amp = tsallis_entropy_amp(p_amp, q=q)
        s1_amp = tsallis_entropy_amp(p_amp, q=1.0)

        sq_f0  = tsallis_entropy_f0(p_f0, q=q)
        s1_f0  = tsallis_entropy_f0(p_f0, q=1.0)

        rows_out.append({
            "participant_id": meta["participant_id"],
            "group": meta["group"],
            "wav_path": meta["wav_path"],
            "q_global": q,
            "tsallis_sq_amp": float(sq_amp),
            "shannon_s1_amp": float(s1_amp),
            "tsallis_sq_f0": float(sq_f0),
            "shannon_s1_f0": float(s1_f0),
        })

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
        w.writeheader()
        w.writerows(rows_out)

    print(f"OK - wrote {len(rows_out)} rows to {out_csv}")

if __name__ == "__main__":
    main()
