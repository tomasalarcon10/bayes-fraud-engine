"""Sequential Bayes for one payment, mirrored in app/bayes.js.

Start from the prior P(F) and update once per event, in a fixed order, with Bayes' rule:
    P(F | e1..ek) = P(ek | F) P(F | e1..ek-1) / [P(ek | F) P(F | e1..ek-1) + P(ek | not F) (1 - P(F | e1..ek-1))]
Events are assumed independent given the class (naive Bayes); the README tests that assumption.
"""
from __future__ import annotations

EVENTS = ["high_amount", "far_from_home", "odd_hour", "new_device"]


def estimate(rows, alpha=1.0):
    """rows: iterable of (fraud, e1, e2, e3, e4). Laplace smoothing alpha keeps every probability off 0 and 1."""
    nf = nl = 0
    cf, cl = [0] * 4, [0] * 4
    for r in rows:
        if r[0]:
            nf += 1
            for i in range(4):
                cf[i] += r[1 + i]
        else:
            nl += 1
            for i in range(4):
                cl[i] += r[1 + i]
    return {"prior": nf / (nf + nl), "n_fraud": nf, "n_legit": nl,
            "p_given_fraud": [(cf[i] + alpha) / (nf + 2 * alpha) for i in range(4)],
            "p_given_legit": [(cl[i] + alpha) / (nl + 2 * alpha) for i in range(4)]}


def steps(model, e, prior=None):
    """Posterior after each event; e is a list of four 0/1 values."""
    p = model["prior"] if prior is None else prior
    out = [p]
    for i in range(4):
        a = model["p_given_fraud"][i] if e[i] else 1 - model["p_given_fraud"][i]
        b = model["p_given_legit"][i] if e[i] else 1 - model["p_given_legit"][i]
        p = a * p / (a * p + b * (1 - p))
        out.append(p)
    return out


def posterior(model, e, prior=None):
    return steps(model, e, prior)[-1]


def confusion(combos, model, threshold, prior=None):
    """combos: list of [e1, e2, e3, e4, n_fraud, n_legit]; flag a payment when the posterior is at least the threshold."""
    tp = fp = fn = tn = 0
    for c in combos:
        flag = posterior(model, c[:4], prior) >= threshold
        if flag:
            tp += c[4]
            fp += c[5]
        else:
            fn += c[4]
            tn += c[5]
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn}


def rates(cm):
    tp, fp, fn, tn = cm["tp"], cm["fp"], cm["fn"], cm["tn"]
    sens = tp / (tp + fn) if tp + fn else 0.0
    spec = tn / (tn + fp) if tn + fp else 0.0
    prec = tp / (tp + fp) if tp + fp else 0.0
    return {"sensitivity": sens, "specificity": spec, "precision": prec, "accuracy": (tp + tn) / (tp + fp + fn + tn),
            "f1": 2 * prec * sens / (prec + sens) if prec + sens else 0.0}
