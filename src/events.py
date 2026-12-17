"""Turn each payment into four yes/no events, using only the card's past (no look-ahead).

E1 high amount     : more than 3 times the card's average so far and over USD 200 (with 5+ past payments),
                     or over USD 500 for a card with less history.
E2 far from home   : merchant more than 120 km from the cardholder's home (Sparkov's stand-in for "another country").
E3 odd hour        : between 22:00 and 03:59 local time.
E4 new device      : an online payment from a device this card has never used.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EVENTS = ["high_amount", "far_from_home", "odd_hour", "new_device"]
NAMES_ES = {"high_amount": "Monto alto", "far_from_home": "Lejos de casa", "odd_hour": "Hora atípica", "new_device": "Dispositivo nuevo"}
SPLIT = 1777608000  # 2026-05-01: estimate on January-April, test on May-June


def km(lat1, lon1, lat2, lon2):
    p = np.pi / 180
    a = np.sin((lat2 - lat1) * p / 2) ** 2 + np.cos(lat1 * p) * np.cos(lat2 * p) * np.sin((lon2 - lon1) * p / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(np.minimum(1, a)))


def build(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values(["unix_time", "trans_num"], kind="stable").reset_index(drop=True)
    g = df.groupby("card").amt
    n_prev = g.cumcount().to_numpy()
    mean_prev = ((g.cumsum() - df.amt) / np.maximum(n_prev, 1)).to_numpy()
    amt = df.amt.to_numpy()
    e1 = np.where(n_prev >= 5, (amt > 3 * mean_prev) & (amt > 200), amt > 500)
    e2 = km(df.lat.to_numpy(), df.long.to_numpy(), df.merch_lat.to_numpy(), df.merch_long.to_numpy()) > 120
    hour = (df.unix_time.to_numpy() // 3600) % 24  # Sparkov stores local clock time as if it were UTC
    e3 = (hour >= 22) | (hour < 4)
    dev = df.device.fillna("").to_numpy()
    e4 = np.zeros(len(df), bool)
    # A device is "new" for a card if the card has used other devices before but never this one.
    used = {}
    for i, (c, d, on) in enumerate(zip(df.card.to_numpy(), dev, df.online.to_numpy())):
        if on and d:
            s = used.setdefault(c, set())
            e4[i] = bool(s) and d not in s
            s.add(d)
    return pd.DataFrame({"t": df.unix_time, "card": df.card, "amt": amt, "fraud": df.is_fraud.astype(int),
                         "high_amount": e1.astype(int), "far_from_home": e2.astype(int), "odd_hour": e3.astype(int), "new_device": e4.astype(int)})


def load():
    f = ROOT / "data" / "events.csv.gz"
    if not f.exists():
        build(pd.read_csv(ROOT / "data" / "stream.csv.gz", keep_default_na=False)).to_csv(f, index=False)
    return pd.read_csv(f)
