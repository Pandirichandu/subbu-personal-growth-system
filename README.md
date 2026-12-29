# Lifetime Personal Growth & Activity Tracking System

A private, single-person, **permanent lifetime habit tracking system** starting **January 1, 2027** — zero yearly resets, editable rules, instant step-by-step highlighting, **Excel + Auto-Sync CSV + Power BI + Installable PWA** ready.

---

## 📁 What's Inside

| File / Folder | Purpose |
|---|---|
| **`START_TRACKER.bat`** | **Fastest 1-click launcher (Windows)!** Starts the local auto-sync server and opens the tracker automatically. Every checkbox click auto-saves live to `data/daily_log_fact.csv`, `data/activities_config.csv`, and `data/app_state.json` — zero manual exporting! |
| **`tracker_server.py`** | Tiny zero-dependency Python auto-sync server powering `START_TRACKER.bat` on `http://127.0.0.1:8765`. |
| **`Quick_Tracker_App.html`** | **Easiest daily tracker!** Installable PWA (Chrome/Edge on PC & Android). Real 1-click checkboxes, **rule badge beside every habit**, **golden step-by-step spotlight** (completing Habit 1 highlights Habit 2 → finishing all auto-opens Dashboard), strict numeric rule check, optional **Voice Quick-Log**, daily reminders, live offline SVG Dashboard, and CSV export/import fallback when opened via `file://`. |
| **`manifest.json` + `sw.js` + `icon-*.png`** | PWA install support ("Install App" / "Add to Home Screen") + offline caching. |
| **`Lifetime_Growth_Tracker.xlsx`** | **Native Excel 2021 workbook** (macro-free!). 5 sheets: `DASHBOARD`, `DAILY_TRACKER` (2027–2031), `ACTIVITIES_CONFIG`, `CALENDAR_DIM` (2027–2036), `RULES_GUIDE` (English + Spanish guide). |
| **`data/activities_config.csv`** | Editable Power BI Dimension table (auto-synced by `START_TRACKER.bat`). |
| **`data/calendar_2027_2036.csv`** | 10-year Power BI Date Dimension (3,653 days). |
| **`data/daily_log_fact.csv`** | Clean production Fact table (headers only — ready for **Jan 1, 2027**, auto-synced!). |
| **`data/sample_demo_2027_2028.csv`** | Optional **demo-only** 2-year sample dataset (7,310 rows) to test Power BI YoY charts immediately. |
| **`powerbi/POWER_BI_SETUP_GUIDE.md`** | Step-by-step Power BI Desktop setup (Star Schema + 5 interactive report pages). |
| **`powerbi/power_query_scripts.pq`** | Ready-to-paste Power Query M scripts pointing directly to `E:\PROJECTS\SUBHU\data\`. |
| **`powerbi/dax_measures.dax`** | Complete DAX library (Daily, Weekly, Monthly, Yearly, YoY, Lifetime, Streaks, Actual vs Target). |
| **`powerbi/dashboard_theme.json`** | Executive Power BI theme JSON. |

---

## ⚡ Quick Start (30 Seconds/Day)

1. **Double-click `START_TRACKER.bat`** *(recommended — enables live Auto-Sync!)*
   - Or double-click `Quick_Tracker_App.html` for standalone offline mode, or open `Lifetime_Growth_Tracker.xlsx`.
2. Follow the **glowing GOLD habit** — read the **Rule** right beside it before marking Done!
3. Optional: enter the actual number (e.g., `60` min, `3.5` L, `6.5` hrs) — strict validation rejects values below/above the rule.
4. Once every habit turns **Green**, your **Dashboard** opens automatically!
5. With `START_TRACKER.bat`, **`data/daily_log_fact.csv` is already updated** — just click **Refresh** in Power BI Desktop!
