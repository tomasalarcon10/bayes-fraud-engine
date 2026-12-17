"""Estimate on January-April, evaluate on May-June, write metrics and the data for the app, charts and Excel."""
import itertools
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bayes as B  # noqa: E402
import events as E  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def combos(df):
    g = df.groupby(E.EVENTS).fraud.agg(["sum", "count"])
    out = []
    for e in itertools.product([0, 1], repeat=4):
        nf, n = (int(g.loc[e, "sum"]), int(g.loc[e, "count"])) if e in g.index else (0, 0)
        out.append(list(e) + [nf, n - nf])
    return out


def main():
    d = E.load()
    tr, te = d[d.t < E.SPLIT], d[d.t >= E.SPLIT]
    model = B.estimate(tr[["fraud"] + E.EVENTS].itertuples(index=False, name=None))
    ctr, cte = combos(tr), combos(te)
    avg_fraud = float(tr[tr.fraud == 1].amt.mean())
    review_cost = 5.0
    t_cost = review_cost / (review_cost + avg_fraud)
    post_te = np.array([B.posterior(model, list(r)) for r in te[E.EVENTS].itertuples(index=False, name=None)])
    y = te.fraud.to_numpy()
    from sklearn.metrics import average_precision_score, roc_auc_score
    res = {}
    for name, t in (("half", 0.5), ("cost", t_cost)):
        cm = B.confusion(cte, model, t)
        res[name] = {"threshold": t, **cm, **B.rates(cm)}
    curve = []
    for t in np.round(np.concatenate([np.linspace(0, 0.05, 26)[1:], np.linspace(0.06, 0.99, 94)]), 4):
        cm = B.confusion(cte, model, float(t))
        curve.append({"t": float(t), **B.rates(cm)})
    lr = [{"event": e, "name_es": E.NAMES_ES[e], "p_fraud": model["p_given_fraud"][i], "p_legit": model["p_given_legit"][i],
           "lr_yes": model["p_given_fraud"][i] / model["p_given_legit"][i], "lr_no": (1 - model["p_given_fraud"][i]) / (1 - model["p_given_legit"][i])} for i, e in enumerate(E.EVENTS)]
    table = []
    for c_tr, c_te in zip(ctr, cte):
        e = c_tr[:4]
        n_tr = c_tr[4] + c_tr[5]
        table.append({"events": e, "naive": B.posterior(model, e), "empirical_train": c_tr[4] / n_tr if n_tr else None, "n_train": n_tr,
                      "test_fraud": c_te[4], "test_legit": c_te[5], "empirical_test": c_te[4] / (c_te[4] + c_te[5]) if c_te[4] + c_te[5] else None})
    # Joint independence check: compare naive posterior with the observed rate in the training months.
    w = np.array([r["n_train"] for r in table])
    gap = np.array([abs(r["naive"] - r["empirical_train"]) if r["empirical_train"] is not None else 0 for r in table])
    metrics = {
        "data": {"payments": len(d), "cards": int(d.card.nunique()), "train": len(tr), "test": len(te), "fraud_train": int(tr.fraud.sum()), "fraud_test": int(te.fraud.sum())},
        "model": model, "likelihoods": lr, "avg_fraud_usd": avg_fraud, "review_cost_usd": review_cost,
        "test": {**res, "roc_auc": float(roc_auc_score(y, post_te)), "pr_auc": float(average_precision_score(y, post_te))},
        "combos": table, "independence_gap_weighted": float((w * gap).sum() / w.sum()),
        "example": {"events": [1, 1, 1, 0], "steps": B.steps(model, [1, 1, 1, 0])},
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))
    (OUT / "app_data.json").write_text(json.dumps({"model": model, "combos_test": cte, "names": [E.NAMES_ES[e] for e in E.EVENTS], "t_cost": t_cost, "curve": curve,
                                                   "avg_fraud": avg_fraud, "review_cost": review_cost}))
    grid = [{"e": list(e), "prior": p, "steps": B.steps(model, list(e), p)} for e in itertools.product([0, 1], repeat=4) for p in (0.001, 0.01, model["prior"], 0.1)]
    th = [{"t": t, "prior": p, **B.confusion(cte, model, t, p)} for t in (0.01, t_cost, 0.2, 0.5, 0.9) for p in (None, 0.005, 0.05)]
    (OUT / "parity.json").write_text(json.dumps({"grid": grid, "confusion": th}))
    print(json.dumps({k: metrics[k] for k in ("data", "likelihoods", "test", "independence_gap_weighted", "example", "avg_fraud_usd")}, indent=1))


def build_app():
    html = (ROOT / "app" / "index.html").read_text(encoding="utf-8")
    html = html.replace("/*BAYES_JS*/", (ROOT / "app" / "bayes.js").read_text(encoding="utf-8")).replace("/*DATA*/null", (OUT / "app_data.json").read_text())
    (OUT / "bayes_fraud_engine.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
    build_app()
