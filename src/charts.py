"""README charts: PNG (kaleido) and interactive HTML."""
import json
import sys
from pathlib import Path

import numpy as np
import plotly.graph_objects as go

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bayes as B  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "charts"
INK, MUTED, GRID = "#1F2430", "#5B6475", "#E3E7EE"
TEAL, ORANGE, RED, LIGHT = "#00798C", "#D9822B", "#B3412E", "#7FB8C2"


def style(fig, title, subtitle=None, h=520, w=1000):
    t = f"<b>{title}</b>" + (f"<br><span style='font-size:13px;color:{MUTED}'>{subtitle}</span>" if subtitle else "")
    fig.update_layout(title=dict(text=t, x=0.01, xanchor="left", y=0.96), font=dict(family="Calibri, Carlito, Arial", size=14, color=INK),
                      paper_bgcolor="white", plot_bgcolor="white", height=h, width=w, margin=dict(l=70, r=30, t=100, b=60))
    fig.update_xaxes(gridcolor=GRID, zerolinecolor="#9AA3B2", linecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor="#9AA3B2", linecolor=GRID)
    return fig


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.write_html(OUT / f"{name}.html", include_plotlyjs="cdn")
    fig.write_image(OUT / f"{name}.png", scale=2)


def base_rate(m):
    M = m["model"]
    pr = np.logspace(-4, -0.5, 200)
    fig = go.Figure()
    for e, name, col in (([1, 0, 0, 0], "High amount only", LIGHT), ([1, 0, 1, 0], "High amount + odd hour", TEAL), ([1, 1, 1, 0], "+ far from home", ORANGE), ([1, 1, 1, 1], "All four events", RED)):
        fig.add_trace(go.Scatter(x=pr * 100, y=[B.posterior(M, e, p) * 100 for p in pr], mode="lines", name=name, line=dict(color=col, width=2.6)))
    fig.add_vline(x=M["prior"] * 100, line=dict(color=MUTED, dash="dot"), annotation_text=f"Base rate {M['prior'] * 100:.2f}%", annotation_position="top left")
    fig.update_xaxes(type="log", title="Prior P(fraud) before any evidence (%)"); fig.update_yaxes(title="Posterior P(fraud | evidence) (%)", range=[0, 102])
    fig.update_layout(legend=dict(x=0.62, y=0.25))
    p1 = B.posterior(M, [1, 0, 0, 0])
    style(fig, f"The same evidence means different things at different base rates",
          f"A high amount alone, at the {M['prior'] * 100:.2f}% base rate, gives only {p1 * 100:.1f}%: P(high | fraud) = {M['p_given_fraud'][0] * 100:.0f}% is not P(fraud | high)", h=500)
    save(fig, "base_rate_effect")


def calibration(m):
    c = [r for r in m["combos"] if r["test_fraud"] + r["test_legit"] > 0]
    n = np.array([r["test_fraud"] + r["test_legit"] for r in c])
    obs = np.array([r["test_fraud"] / (r["test_fraud"] + r["test_legit"]) for r in c])
    nv = np.array([r["naive"] for r in c])
    lab = ["+".join(k for k, v in zip(["amt", "far", "hour", "dev"], r["events"]) if v) or "none" for r in c]
    fig = go.Figure([go.Scatter(x=[0, 100], y=[0, 100], mode="lines", line=dict(color="#C9CED8", dash="dot"), showlegend=False),
                     go.Scatter(x=nv * 100, y=obs * 100, mode="markers+text", text=[l if (k >= 300 and abs(a - b) > 0.03) or (k >= 300 and a < 0.9) else "" for l, k, a, b in zip(lab, n, nv, obs)], textposition="middle right", textfont=dict(size=11, color=MUTED),
                                marker=dict(size=6 + 5 * np.log10(n), color=TEAL, opacity=0.8), showlegend=False)])
    fig.update_xaxes(title="Naive Bayes posterior (%)", range=[-3, 110]); fig.update_yaxes(title="Share that was fraud in May-June (%)", range=[-3, 105])
    style(fig, "Naive Bayes assumes the events are independent; for some combinations that is off by 10 points",
          "Each dot is one of the 16 event combinations (size = number of payments). On the diagonal, the naive posterior is right", h=560)
    save(fig, "naive_vs_observed")


def threshold(m):
    d = json.loads((ROOT / "outputs" / "app_data.json").read_text())
    c = d["curve"]
    t = [x["t"] * 100 for x in c]
    fig = go.Figure([go.Scatter(x=t, y=[x["sensitivity"] * 100 for x in c], mode="lines", name="Sensitivity (fraud caught)", line=dict(color=TEAL, width=2.6)),
                     go.Scatter(x=t, y=[x["precision"] * 100 for x in c], mode="lines", name="Precision (alerts that are fraud)", line=dict(color=ORANGE, width=2.6)),
                     go.Scatter(x=t, y=[x["specificity"] * 100 for x in c], mode="lines", name="Specificity (legit left alone)", line=dict(color=MUTED, width=1.8, dash="dot"))])
    h, k = m["test"]["half"], m["test"]["cost"]
    fig.add_vline(x=50, line=dict(color=INK, dash="dash"), annotation_text="0.5", annotation_position="bottom right")
    fig.add_vline(x=k["threshold"] * 100, line=dict(color=RED, dash="dash"), annotation_text=f"Cost threshold {k['threshold'] * 100:.2f}%", annotation_position="bottom right")
    fig.update_xaxes(type="log", title="Flag when the posterior is at least (%)"); fig.update_yaxes(title="%", range=[0, 103])
    fig.update_layout(legend=dict(orientation="h", y=1.08))
    style(fig, f"At 0.5 the engine catches {h['sensitivity'] * 100:.0f}% of fraud; at the cost threshold, {k['sensitivity'] * 100:.0f}%",
          f"A review costs USD {m['review_cost_usd']:.0f} and a missed fraud USD {m['avg_fraud_usd']:.0f}, so it pays to flag far below 50%", h=520)
    save(fig, "threshold_tradeoff")


def surface(m):
    pr = np.logspace(-4, -0.3, 60)
    lr = np.logspace(-1, 3, 60)
    z = [[p * l / (p * l + 1 - p) * 100 for p in pr] for l in lr]
    fig = go.Figure(go.Surface(x=np.log10(pr * 100), y=np.log10(lr), z=z, colorscale=[[0, "#F3F4F7"], [0.5, LIGHT], [1, TEAL]], colorbar=dict(title="Posterior %", len=0.6)))
    fig.update_layout(scene=dict(xaxis=dict(title="Prior (%)", tickvals=[-2, -1, 0, 1], ticktext=["0.01", "0.1", "1", "10"]),
                                 yaxis=dict(title="Likelihood ratio of the evidence", tickvals=[-1, 0, 1, 2, 3], ticktext=["0.1", "1", "10", "100", "1,000"]),
                                 zaxis_title="P(fraud | evidence) %", camera=dict(eye=dict(x=1.7, y=-1.5, z=0.8))), margin=dict(l=20, r=20, t=100, b=20))
    style(fig, "Bayes' rule as a surface: posterior = prior × LR / (prior × LR + 1 − prior)", "The posterior climbs only when strong evidence meets a prior that is not tiny", h=700)
    save(fig, "bayes_surface_3d")


if __name__ == "__main__":
    m = json.loads((ROOT / "outputs" / "metrics.json").read_text())
    base_rate(m); calibration(m); threshold(m); surface(m)
