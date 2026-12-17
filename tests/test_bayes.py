import itertools
import json
import math
import sys
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import bayes as B  # noqa: E402

M = {"prior": 0.025, "p_given_fraud": [0.62, 0.25, 0.85, 0.12], "p_given_legit": [0.03, 0.056, 0.23, 0.0008]}


def test_sequential_equals_one_shot_bayes_with_product_of_likelihood_ratios():
    for e in itertools.product([0, 1], repeat=4):
        lr = math.prod((M["p_given_fraud"][i] if e[i] else 1 - M["p_given_fraud"][i]) / (M["p_given_legit"][i] if e[i] else 1 - M["p_given_legit"][i]) for i in range(4))
        odds = M["prior"] / (1 - M["prior"]) * lr
        assert abs(B.posterior(M, list(e)) - odds / (1 + odds)) < 1e-12


def test_order_of_events_does_not_change_the_final_posterior():
    e = [1, 0, 1, 1]
    for perm in itertools.permutations(range(4)):
        m2 = {"prior": M["prior"], "p_given_fraud": [M["p_given_fraud"][i] for i in perm], "p_given_legit": [M["p_given_legit"][i] for i in perm]}
        assert abs(B.posterior(m2, [e[i] for i in perm]) - B.posterior(M, e)) < 1e-12


def test_textbook_example_low_base_rate():
    m = {"prior": 0.0025, "p_given_fraud": [0.93, 0.5, 0.5, 0.5], "p_given_legit": [0.021, 0.5, 0.5, 0.5]}
    assert round(B.posterior(m, [1, 0, 0, 0]), 4) == round(0.93 * 0.0025 / (0.93 * 0.0025 + 0.021 * 0.9975), 4) == 0.0999


def test_laplace_smoothing_keeps_probabilities_off_zero_and_one():
    rows = [(1, 1, 0, 0, 0)] * 5 + [(0, 0, 0, 0, 0)] * 95
    m = B.estimate(rows)
    assert 0 < min(m["p_given_fraud"] + m["p_given_legit"]) and max(m["p_given_fraud"] + m["p_given_legit"]) < 1
    assert m["p_given_fraud"][0] == 6 / 7 and m["p_given_legit"][0] == 1 / 97 and m["prior"] == 0.05


def test_confusion_matrix_counts_every_payment_once():
    combos = [list(e) + [3 * sum(e), 10 + sum(e)] for e in itertools.product([0, 1], repeat=4)]
    cm = B.confusion(combos, M, 0.5)
    assert sum(cm.values()) == sum(c[4] + c[5] for c in combos)
    r = B.rates(cm)
    assert 0 <= r["precision"] <= 1 and abs(r["f1"] - 2 * r["precision"] * r["sensitivity"] / (r["precision"] + r["sensitivity"])) < 1e-12


def test_excel_workbooks_match_python():
    m = json.loads((ROOT / "outputs" / "metrics.json").read_text())
    wb = load_workbook(ROOT / "excel" / "78_Esqueleto_Bayes.xlsx", data_only=True)
    assert abs(wb["Secuencial"]["G13"].value - m["example"]["steps"][-1]) < 1e-12
    assert abs(wb["Arbol"]["D17"].value - m["example"]["steps"][1]) < 1e-12
    assert abs(wb["Matriz"]["B11"].value - m["test"]["half"]["sensitivity"]) < 1e-12
    answers = [r[1].value for r in wb["Ejercicios"].iter_rows(min_col=1, max_col=2) if r[0].value == "Respuesta"]
    assert answers[0] == 0.0999 and len(answers) == 6


def test_readme_numbers_match_metrics():
    m = json.loads((ROOT / "outputs" / "metrics.json").read_text())
    readme = (ROOT / "README.md").read_text()
    t = m["test"]
    for s in (f"{t['half']['sensitivity'] * 100:.1f}%", f"{t['half']['precision'] * 100:.1f}%", f"{t['cost']['sensitivity'] * 100:.1f}%",
              f"{t['roc_auc']:.3f}", f"{m['example']['steps'][1] * 100:.1f}%", f"{m['data']['test']:,}"):
        assert s in readme, s
