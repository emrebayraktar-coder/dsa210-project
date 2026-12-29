"""Turn the raw #Secim2023 Twitter files into two tidy tables.

Put the files from https://doi.org/10.7910/DVN/QJA1ZW anywhere under data/raw/dataverse/.
The file format follows the authors' own notebook (github.com/ViralLab/Secim2023_Dataset):
  account_statistics_YYYY-MM.jsons.gz  one account per line, 'stats' = {date: {followers, ...}}
  <City>_YYYY-MM.jsons.gz              one trend snapshot per line
"""
import gzip
import json
import unicodedata
from collections import Counter
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CITIES = {"Adana": "ADANA", "Ankara": "ANKARA", "Antalya": "ANTALYA", "Bursa": "BURSA",
          "Diyarbakır": "DİYARBAKIR", "Eskişehir": "ESKİŞEHİR", "Gaziantep": "GAZİANTEP",
          "Istanbul": "İSTANBUL", "Izmir": "İZMİR", "Kayseri": "KAYSERİ", "Konya": "KONYA",
          "Mersin": "MERSİN", "Turkey": "TURKEY"}


def read_jsons(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def load_followers(files):
    rows = [(a["screen_name"].lower(), day, s["followers"])
            for f in files for a in read_jsons(f) for day, s in a["stats"].items()]
    d = pd.DataFrame(rows, columns=["handle", "date", "followers"])
    d["date"] = pd.to_datetime(d["date"], format="mixed", utc=True).dt.date
    return d.drop_duplicates(["handle", "date"], keep="last").sort_values(["handle", "date"])


def load_trends(files):
    """Count, per city and day, in how many snapshots each topic was trending."""
    count = Counter()
    for f in files:
        city = CITIES[unicodedata.normalize("NFC", f.name).split("_")[0]]
        for snap in read_jsons(f):
            day = snap["created_at"][:10]
            for name in {t["name"].lower() for t in snap["trends"]}:
                count[city, day, name] += 1
    rows = [(*k, v) for k, v in count.items()]
    return pd.DataFrame(rows, columns=["province", "date", "topic", "snapshots"]).sort_values(
        ["province", "date", "snapshots"], ascending=[True, True, False])


def main(raw=ROOT / "data/raw/dataverse", out=ROOT / "data/processed"):
    files = sorted(Path(raw).rglob("*.jsons.gz"))
    stats = [f for f in files if f.name.startswith("account_statistics")]
    trends = [f for f in files if unicodedata.normalize("NFC", f.name).split("_")[0] in CITIES]
    if not stats or not trends:
        raise SystemExit(f"Found {len(stats)} account and {len(trends)} trend files under {raw}. "
                         "Download them from https://doi.org/10.7910/DVN/QJA1ZW first.")
    fol, tr = load_followers(stats), load_trends(trends)
    fol.to_csv(Path(out) / "followers_daily.csv", index=False)
    tr.to_csv(Path(out) / "trends_daily.csv.gz", index=False)
    pol = pd.read_csv(ROOT / "data/processed/politicians.csv")
    print(f"followers: {fol.handle.nunique()} accounts, {fol.date.min()} to {fol.date.max()}, "
          f"{fol.handle.drop_duplicates().isin(pol.handle).mean():.0%} matched to a party")
    print(f"trends: {tr.province.nunique()} places, {tr.date.min()} to {tr.date.max()}")


if __name__ == "__main__":
    main()
