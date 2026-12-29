"""Clean the 14 May 2023 parliamentary results (source: YSK, via the turkeyelections R package).

The raw table has 87 electoral districts, not 81 provinces: Istanbul and Ankara are
split in 3, Izmir and Bursa in 2. Votes are summed to province level and the
percentages are recomputed from the sums (averaging percentages would be wrong).
"""
from pathlib import Path
import pandas as pd
import pyreadr

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data/raw", ROOT / "data/processed"

# Short names match the "Party Short" labels in TwitterAccountList.csv.
# HDP ran under the Green Left Party (YSP) list in 2023.
PARTIES = {"AK_Parti": "AKP", "CHP": "CHP", "MHP": "MHP", "IYI_Parti": "IYI",
           "YESIL_SOL_PARTI": "HDP", "YENIDEN_REFAH": "YRP", "ZAFER_PARTISI": "ZAFER",
           "TIP": "TIP", "BBP": "BBP", "MEMLEKET": "MEMLEKET"}

d = pyreadr.read_r(str(RAW / "genel_secim_2023_il.RData"))["genel_secim_2023_il"]
d["province"] = d["Il"].str.strip().str.replace(r"-\d$", "", regex=True)
d = d.rename(columns={"Kayitli_Secmen_Sayisi": "registered", "Oy_Kullanan_Secmen_Sayisi": "voted",
                      "Gecerli_Oy_Toplami": "valid", **PARTIES})
p = list(PARTIES.values())
prov = d.groupby("province")[["registered", "voted", "valid"] + p].sum()
for c in p:
    # Zero votes in a whole province means the party had no list there (e.g. CHP and IYI ran
    # joint lists in some provinces), so the share is missing, not 0%.
    prov[c + "_pct"] = (100 * prov[c] / prov["valid"]).where(prov[c] > 0)
prov["turnout_pct"] = 100 * prov["voted"] / prov["registered"]
assert len(prov) == 81, len(prov)
assert (prov[p].sum(axis=1) <= prov["valid"]).all()
prov.round(3).to_csv(OUT / "election_by_province.csv")

n = pyreadr.read_r(str(RAW / "genel_secim_2023_turkiye.RData"))["genel_secim_2023_turkiye"]
names = {"Adalet ve Kalkınma Partisi": "AKP", "Cumhuriyet Halk Partisi": "CHP",
         "Milliyetçi Hareket Partisi": "MHP", "İYİ Parti": "IYI",
         "Yeşiller ve Sol Gelecek Partisi": "HDP", "Yeniden Refah Partisi": "YRP",
         "Zafer Partisi": "ZAFER", "Türkiye İşçi Partisi": "TIP",
         "Büyük Birlik Partisi": "BBP", "Memleket Partisi": "MEMLEKET"}
n["party"] = n["Parti"].map(names)
n = n.dropna(subset="party")[["party", "Oy", "Yuzde"]].rename(columns={"Oy": "votes", "Yuzde": "vote_pct"})
assert len(n) == len(names)
n.to_csv(OUT / "election_national.csv", index=False)

# National totals also contain votes cast abroad and at customs, so they must be >= province sums.
chk = n.set_index("party")["votes"].to_frame("national").join(prov[p].sum().rename("provinces"))
chk["abroad_share_pct"] = (100 * (1 - chk["provinces"] / chk["national"])).round(2)
print(chk)
