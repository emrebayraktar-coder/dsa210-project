"""Clean the politician account list published by the dataset's authors (ViralLab)."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "data/raw/TwitterAccountList.csv", encoding="utf-8-sig")
d["handle"] = d["Twitter"].str.lower().str.extract(r"(?:twitter|x)\.com/@?(\w+)")[0]
d["party"] = d["Party Short"].replace({"TİP": "TIP", "BAĞIMSIZ": "INDEPENDENT"})
n0 = len(d)
d = d.dropna(subset=["handle", "party"])

# Eight politicians are listed under two parties because they left AKP or CHP for the
# newly founded GELECEK or MEMLEKET. Keep the newer party.
new = d["party"].isin(["GELECEK", "MEMLEKET"])
d = (d.assign(new=new).sort_values("new", ascending=False, kind="stable")
      .drop_duplicates("handle").sort_index())
d = d.rename(columns={"Full Name": "name", "Notes": "role_or_province"})
d[["handle", "name", "party", "role_or_province"]].to_csv(
    ROOT / "data/processed/politicians.csv", index=False)
print(f"{n0} rows -> {len(d)} unique accounts with a party")
print(d["party"].value_counts().to_string())
