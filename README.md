# Does Twitter Popularity Reflect Real Votes? — #Seçim2023

**DSA 210 – Introduction to Data Science | Course Project**
Emre Bayraktar

## Motivation

Social media is often treated as a mirror of public opinion: a politician with millions of followers, or a party that dominates a city's trending topics, *looks* like it is winning. But do those online signals actually match what happens at the ballot box?

The 2023 Turkish general election is a good test case. Social media played a huge role in the campaign, and a large public dataset of Turkish political Twitter activity exists from the months leading up to it.

## Research Question

**Do online signals on Twitter (follower growth of politicians, party-level popularity and city-level trending topics) align with the actual vote shares in the 14 May 2023 Turkish general election?**

### Hypotheses

- **H1:** Parties whose politicians gained followers faster before the election also received higher vote shares.
- **H2:** In provinces where a party/alliance was more visible in local trending topics, that party/alliance received a higher vote share.
- **H0 (null):** Twitter popularity signals are unrelated to actual election outcomes.

## Data

| Source | What it provides |
|---|---|
| [#Seçim2023 dataset](https://github.com/ViralLab/Secim2023_Dataset) (Najafi et al., *Scientific Reports*, 2024), [Harvard Dataverse](https://doi.org/10.7910/DVN/QJA1ZW) | Twitter accounts of ~1,570 Turkish politicians, their follower statistics over time, party membership statistics, city-level trending topics |
| Official 2023 election results (YSK) | Province-level vote shares for parties and presidential candidates |

## Planned Methodology

1. **Data collection & cleaning:** load the #Seçim2023 files and match them with province-level election results.
2. **Exploratory Data Analysis:** follower growth over time by party, trending topic frequency by city, distribution of vote shares.
3. **Hypothesis testing:** correlation analysis (Pearson / Spearman) and statistical tests between online signals and vote shares.
4. **(Optional) Modeling:** a simple regression model to check whether Twitter features explain variation in vote shares across provinces.

## Repository Structure

```
├── data/          # raw and processed data, see data/SOURCES.md
├── src/           # cleaning scripts, run in numeric order
├── notebooks/     # analysis notebooks (01_eda.ipynb)
├── figures/       # generated plots
└── README.md
```

To reproduce: `pip install -r requirements.txt`, run the scripts in `src/`, then the notebooks. `03_load_twitter.py` needs the Dataverse files, which are not stored here.

## AI Usage

Claude (Anthropic) was used for coding, data analysis and figures in this project.

## Reference

Najafi, A., Mugurtay, N., Zouzou, Y., Demirci, E., Demirkiran, S., Karadeniz, H. A., & Varol, O. (2024). First public dataset to study 2023 Turkish general election. *Scientific Reports*, 14, 8794. https://doi.org/10.1038/s41598-024-58006-w
