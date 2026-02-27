import json
from collections import defaultdict

import numpy as np

from utils.paths import P_CACHE_DIR, Q_FOLDS_DIR
from modules.extract_features.tsallis_q_gridsearch import grid_search_q

def _load_cache_index():
    idx = []
    for npz in P_CACHE_DIR.glob("*.npz"):
        d = np.load(npz, allow_pickle=False)
        meta = json.loads(str(d["meta"]))
        idx.append((npz, meta))
    return idx

def _group_by_participant(cache_index):
    by_pid = defaultdict(list)
    for npz, meta in cache_index:
        by_pid[meta["participant_id"]].append((npz, meta))
    return by_pid

def _kfold_participants(pids, k=5, seed=0):
    rng = np.random.default_rng(seed)
    pids = np.array(sorted(pids))
    rng.shuffle(pids)
    folds = np.array_split(pids, k)
    for i in range(k):
        test = set(folds[i].tolist())
        train = set([p for p in pids.tolist() if p not in test])
        yield i, train, test

def _stack_p(cache_index, pids_set, target_group, which="p_amp"):
    mats = []
    for npz, meta in cache_index:
        if meta["participant_id"] not in pids_set:
            continue
        if meta["group"] != target_group:
            continue
        d = np.load(npz, allow_pickle=False)
        mats.append(d[which].astype(float))
    if len(mats) == 0:
        return np.empty((0, 0), dtype=float)
    return np.vstack([m.reshape(1, -1) for m in mats])

def main():
    Q_FOLDS_DIR.mkdir(parents=True, exist_ok=True)

    cache_index = _load_cache_index()
    if len(cache_index) == 0:
        raise RuntimeError("p_cache vazio. Rode compute_p_cache.py antes.")

    by_pid = _group_by_participant(cache_index)
    all_pids = list(by_pid.keys())

    # pesos da combinação (q global)
    w_amp = 1.0
    w_f0 = 1.0

    results = []
    for fold_id, train_pids, test_pids in _kfold_participants(all_pids, k=5, seed=42):
        # Treino: matrizes (n, B) para cada grupo e cada tipo de p
        p_amp_PD = _stack_p(cache_index, train_pids, "PD", which="p_amp")
        p_amp_HC = _stack_p(cache_index, train_pids, "HC", which="p_amp")
        p_f0_PD  = _stack_p(cache_index, train_pids, "PD", which="p_f0")
        p_f0_HC  = _stack_p(cache_index, train_pids, "HC", which="p_f0")

        # sanity: precisa de dados
        if p_amp_PD.size == 0 or p_amp_HC.size == 0 or p_f0_PD.size == 0 or p_f0_HC.size == 0:
            raise RuntimeError(f"Fold {fold_id}: faltam amostras em algum grupo para amplitude/F0.")

        # grid search separado (retorna q_grid e scores)
        res_amp, _ = grid_search_q(p_amp_PD, p_amp_HC)
        res_f0,  _ = grid_search_q(p_f0_PD,  p_f0_HC)

        # combinar scores por q (assumindo mesma malha q_min/q_max/q_step default)
        q_grid = res_amp.q_grid
        if not np.allclose(q_grid, res_f0.q_grid):
            raise RuntimeError("q_grid difere entre amplitude e F0. Verifique parâmetros de grid_search_q.")

        score_global = w_amp * res_amp.scores + w_f0 * res_f0.scores
        if not np.any(np.isfinite(score_global)):
            q_global = float("nan")
        else:
            q_global = float(q_grid[int(np.nanargmax(score_global))])

        out = {
            "fold_id": fold_id,
            "train_pids": sorted(list(train_pids)),
            "test_pids": sorted(list(test_pids)),
            "q_grid": q_grid.tolist(),
            "score_amp": res_amp.scores.tolist(),
            "score_f0": res_f0.scores.tolist(),
            "score_global": score_global.tolist(),
            "q_opt_amp": float(res_amp.q_opt),
            "q_opt_f0": float(res_f0.q_opt),
            "q_global_fold": q_global,
        }
        results.append(out)

        with open(Q_FOLDS_DIR / f"fold_{fold_id:02d}.json", "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)

        print(f"Fold {fold_id}: q_global={q_global:.3f} (q_amp={res_amp.q_opt:.3f}, q_f0={res_f0.q_opt:.3f})")

    # q final (mediana dos folds válidos)
    q_vals = np.array([r["q_global_fold"] for r in results], dtype=float)
    q_vals = q_vals[np.isfinite(q_vals)]
    q_final = float(np.median(q_vals)) if q_vals.size else float("nan")

    summary = {"q_global_final": q_final, "q_folds": q_vals.tolist()}
    with open(Q_FOLDS_DIR / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"OK - q_global_final = {q_final:.3f}")

if __name__ == "__main__":
    main()
