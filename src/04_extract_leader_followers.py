"""Recover daily follower changes of 8 party leaders from the authors' published figure.

Interim source while Harvard Dataverse is offline. The figure
(ViralLab/Secim2023_Dataset, notebooks/figures/politician_followerchange.pdf) is a vector
PDF, so each daily value is a line whose height can be converted back using the axis ticks.
"""
import re
import zlib
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
# Panel order and names come from LEADER_INFO in the authors' notebook.
LEADERS = [("Recep Tayyip Erdoğan", "AKP"), ("Devlet Bahçeli", "MHP"), ("Kemal Kılıçdaroğlu", "CHP"),
           ("Meral Akşener", "IYI"), ("Ali Babacan", "DEVA"), ("Gültekin Uysal", "DP"),
           ("Ahmet Davutoğlu", "GELECEK"), ("Pervin Buldan", "HDP")]
NUM = r"(-?[\d.]+)"
SEG = re.compile(rf"{NUM} {NUM} m\s+{NUM} {NUM} l\s")
RECT = re.compile(rf"{NUM} {NUM} m\s+{NUM} {NUM} l\s+{NUM} {NUM} l\s+{NUM} {NUM} l\s+h")

pdf = (ROOT / "data/raw/politician_followerchange.pdf").read_bytes()
streams = []
for m in re.finditer(rb"stream\r?\n(.*?)endstream", pdf, re.S):
    try:
        streams.append(zlib.decompress(m[1]).decode("latin1"))
    except zlib.error:
        pass
s = max(streams, key=len)

panels = []
for m in RECT.finditer(s):
    v = list(map(float, m.groups()))
    x0, y0, x1, y1 = v[0], v[1], v[2], v[5]
    if 300 < x1 - x0 < 600:
        panels.append((x0, y0, x1, y1))
panels = list(dict.fromkeys(panels))
assert len(panels) == 8, panels

# Two labelled y-axis ticks per panel (values read from the axis labels), lowest to highest.
TICKS = [(-10000, 10000), (0, 2000), (-10000, 10000), (-10000, 0), (0, 1000), (0, 1000), (0, 500), (0, 200)]
segs = [tuple(map(float, m.groups())) for m in SEG.finditer(s)]
xt = sorted({a for a, b, c, d in segs if a == c and abs(b - panels[0][1]) < .01 and b - d > 3})
DAY = (xt[1] - xt[0]) / 14  # first two x ticks are 2022-07-01 and 2022-07-15

rows = []
for (x0, y0, x1, y1), (name, party), (lo, hi) in zip(panels, LEADERS, TICKS):
    inside = lambda y: y0 - 1 <= y <= y1 + 1
    yt = sorted({b for a, b, c, d in segs if abs(a - x0) < .01 and abs(c - x0 + 3.5) < .01 and inside(b)})
    scale = (hi - lo) / (yt[-1] - yt[0])
    left = min(a for a, *_ in segs if x0 < a < x1)
    for a, b, c, d in segs:
        if a == c and x0 < a < x1 and inside(b) and inside(d) and abs(b - y0) > .01:
            day = pd.Timestamp("2022-07-01") + pd.Timedelta(days=round((a - left) / DAY))
            rows.append((name, party, day.date(), round((d - b) * scale)))

d = pd.DataFrame(rows, columns=["leader", "party", "date", "follower_change"])
assert (d.groupby("leader").size() == 91).all() and not d.duplicated(["leader", "date"]).any()
d.to_csv(ROOT / "data/processed/leader_follower_change_2022Q3.csv", index=False)

t = d.groupby(["leader", "party"], sort=False)["follower_change"].agg(["sum", "median", "min", "max"])
print(d.date.min(), d.date.max())
print(t)
