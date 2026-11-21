# mortgage-rate
Mortgage rate feed for paysonguy.com: https://paysonguy-ops.github.io/mortgage-rate/rate.json

- **Daily (business days):** `daily30`, `daily15`, `dailyAsOf` from Optimal Blue Mortgage Market Indices via FRED (OBMMIC30YF, OBMMIC15YF). FRED label "Copyrighted: Citation required": show "Source: Optimal Blue via FRED".
- **Weekly:** `rate`, `asOf`, `source` (original keys, unchanged meaning) and `pmms_30yr`, `pmms_15yr`, `pmms_date` from Freddie Mac PMMS via FRED (MORTGAGE30US, MORTGAGE15US).

GitHub Actions runs `update.py` Mon-Fri at 13:30, 16:30 and 21:30 UTC (6:30 AM, 9:30 AM, 2:30 PM Arizona). FRED usually posts the prior business day's Optimal Blue value around 13:00 UTC. A failed fetch keeps the old file and fails the run.
