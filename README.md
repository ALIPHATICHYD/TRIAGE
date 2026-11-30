# Triage

**Which health systems are still bleeding after the pandemic, and what would actually help?**

Team Alpha · 10Alytics Global Hackathon 2026 · Health track

Triage compares 212 health regions in 32 countries with their own 2018–2019 baseline on four signs: elective backlog, emergency 4-hour performance, staff vacancies and burnout. Each region is grouped as **Critical**, **Recovering** or **Resilient**. For every region the app gives a short briefing and a length-of-stay calculator.

## Headline findings

| Finding | Figure |
| --- | --- |
| Elective waits nearly doubled | 9.0 weeks (2019) → 17.0 weeks (2021) |
| UK vs EU elective wait, 2024 | 15.5 vs 11.5 weeks; all 12 UK regions Critical |
| UK vacancy rate vs EU, 2024 | 13.6% vs 7.2% (1.9×) on 13.4% less spending per person |
| Emergency 4-hour performance | 81.2% (2018–19) → 64.9% (2022) → 71.5% (2024) |
| Longer stays than country median | 105 of 212 regions |
| Triage groups (k-means, k = 3) | 15 Critical · 79 Recovering · 118 Resilient |

All figures were recalculated independently in the team's verification workbook.

## Repository layout

```
data/       hackathon CSVs (synthetic)
analysis/   load.py → model.py (triage, efficiency, length of stay) → outputs.py (charts, findings, app data)
report/     charts/*.png and findings.json
app/        the web app: index.html + data.json (static, no build step)
tests/      checks that the headline numbers still hold
```

## Run it

```bash
pip install -r requirements.txt
make all     # rebuild charts, report/findings.json and app/data.json from data/
make test    # check the headline numbers
make serve   # open http://localhost:8000
```

## Deploy on Vercel

The app is a static site, so there is nothing to build. `vercel.json` serves the `app/` folder.

1. Import this repository at vercel.com/new.
2. Leave Framework as "Other". The build settings come from `vercel.json`.
3. Deploy.

## Method, briefly

- **Triage:** four measures per region (2024 elective wait ÷ 2018–19 wait, change in emergency 4-hour performance, 2024 vacancy rate, 2024 burnout index), standardised, then k-means (k = 3, 50 starts, seed 42). Groups are named by mean standardised pressure. Re-run with k = 4: the most strained group has 14 regions and still holds all 12 UK regions.
- **Efficiency:** residual of a regression of a performance score (emergency 4-hour, −elective wait, −readmissions) on log spending per person and on doctors, nurses and beds per 1,000 (R² = 0.43).
- **Length of stay:** each region against the median and the best region in its own country. The data has no admissions or occupied bed-days, so we report bed-days per 1,000 stays, not beds freed.
- **Limits:** descriptive, not causal. Spending and staffing do not predict waits out of sample (cross-validated R² near zero), so the calculator is arithmetic only.

## Data

Synthetic data simulated for the 10Alytics Global Hackathon 2026. Not real-world figures; regions are fictional and only country names and reference attributes are real.

## Team

Fuad Adegoke (team lead) · Joseph Afolayan · Abdullah Oyetoro
