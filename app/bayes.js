// Mirrors src/bayes.py.
(function (g) {
  function steps(m, e, prior) {
    let p = prior === undefined || prior === null ? m.prior : prior;
    const out = [p];
    for (let i = 0; i < 4; i++) {
      const a = e[i] ? m.p_given_fraud[i] : 1 - m.p_given_fraud[i];
      const b = e[i] ? m.p_given_legit[i] : 1 - m.p_given_legit[i];
      p = a * p / (a * p + b * (1 - p));
      out.push(p);
    }
    return out;
  }
  const posterior = (m, e, prior) => steps(m, e, prior)[4];
  function confusion(combos, m, t, prior) {
    let tp = 0, fp = 0, fn = 0, tn = 0;
    for (const c of combos) { if (posterior(m, c.slice(0, 4), prior) >= t) { tp += c[4]; fp += c[5]; } else { fn += c[4]; tn += c[5]; } }
    return { tp, fp, fn, tn };
  }
  function rates(cm) {
    const { tp, fp, fn, tn } = cm;
    const sens = tp + fn ? tp / (tp + fn) : 0, spec = tn + fp ? tn / (tn + fp) : 0, prec = tp + fp ? tp / (tp + fp) : 0;
    return { sensitivity: sens, specificity: spec, precision: prec, accuracy: (tp + tn) / (tp + fp + fn + tn), f1: prec + sens ? 2 * prec * sens / (prec + sens) : 0 };
  }
  g.BY = { steps, posterior, confusion, rates };
})(typeof window !== "undefined" ? window : globalThis);
