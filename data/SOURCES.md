# Data sources

| File | Source |
|---|---|
| `raw/TwitterAccountList.csv` | https://github.com/ViralLab/Secim2023_Dataset (Najafi et al., 2024, Scientific Reports) |
| `raw/genel_secim_2023_*.RData` | https://github.com/ozancanozdemir/turkeyelections (MIT), original source: YSK |
| `raw/politician_followerchange.pdf` | Figure from https://github.com/ViralLab/Secim2023_Dataset; daily values recovered by `src/04_extract_leader_followers.py` |
| `raw/dataverse/` (not committed) | https://doi.org/10.7910/DVN/QJA1ZW |

`processed/` is produced by the scripts in `src/`, run in numeric order.

**Note:** Harvard Dataverse is offline until the week of 4 January 2027. Until then,
`leader_follower_change_2022Q3.csv` (8 leaders, Jul-Sep 2022) is used as an interim source for H1.
