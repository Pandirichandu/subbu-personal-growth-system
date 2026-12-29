# Power BI Desktop Setup Guide — Lifetime Personal Growth Tracker

Connect your **permanent lifetime habit history** (starting **January 1, 2027**) to interactive Power BI dashboards in under 10 minutes.

---

## 1. Architecture (Star Schema)

```mermaid
flowchart LR
    Cal["Dim_Calendar (2027–2036)"] -->|1 : * Date| Fact["Fact_DailyLog (Lifetime History)"]
    Act["Dim_Activities (Editable Rules)"] -->|1 : * ActivityID| Fact
    Measures["_Measures (DAX Library)"] -.-> Fact
```

- **Zero yearly reset**: Keep appending to `data/daily_log_fact.csv` (or `Lifetime_Growth_Tracker.xlsx`) forever — 2027, 2028, 2029... stay in one table so YoY & Lifetime reports work automatically.
- **Add new activities anytime**: Add a row to `activities_config.csv` (or inside `Quick_Tracker_App.html` → Settings) and click **Refresh** in Power BI.

---

## 2. Step-by-Step Import

1. Open **Power BI Desktop**.
2. Click **View → Themes → Browse for themes** → choose `powerbi/dashboard_theme.json`.
3. Click **Home → Transform data → Transform data** (opens Power Query Editor).
4. Create **3 Blank Queries** (`New Source → Blank Query`), open **Advanced Editor**, and paste the three queries from `powerbi/power_query_scripts.pq`:
   - `Dim_Calendar`
   - `Dim_Activities`
   - `Fact_DailyLog` *(Tip: want to preview charts with 2 full years of YoY visuals immediately? Temporarily point to `sample_demo_2027_2028.csv`, then switch back to `daily_log_fact.csv` on Jan 1, 2027!)*
   - *(Or use **Option B** in `power_query_scripts.pq` to read directly from `Lifetime_Growth_Tracker.xlsx`!)*
5. Click **Close & Apply**.
6. In **Model view**, verify relationships:
   - `Dim_Calendar[Date]` **(1)** → `Fact_DailyLog[Date]` **(*)** (Single direction)
   - `Dim_Activities[ActivityID]` **(1)** → `Fact_DailyLog[ActivityID]` **(*)** (Single direction)
7. Select `Dim_Calendar` → **Table tools → Mark as date table** → pick `Date`.
8. Sort `Dim_Calendar[MonthName]` and `Dim_Calendar[MonthShort]` by `Month`, and `YearMonth` by `YearMonthSort`.
9. Create a blank table named **`_Measures`** (**Home → Enter data**) and paste measures from `powerbi/dax_measures.dax`.

---

## 3. Recommended 5 Dashboard Pages

| Page | Purpose | Key Visuals |
|---|---|---|
| **1. Lifetime Overview** | Instant pulse of discipline | 5 KPI Cards (`Rule Pass %`, `Perfect Days`, `Current Perfect Streak`, `Best Perfect Streak`, `Days Logged`), Bar chart (`Rule Pass %` by Activity), Donut (`Rules Met vs Missed`), Area chart (`Rolling 30D Pass %`) |
| **2. Daily & Weekly Pulse** | Spot weak days & momentum | Matrix (`Activity × DayShort` heatmap), Line chart (`Rolling 7D Pass %`), Daily Checklist table (`Date`, `ActivityName`, `RuleDescription`, `ActualValue`, `RuleMet`) |
| **3. Monthly Progress** | Monthly consistency trends | Clustered Column (`Rule Pass %` by `MonthShort`), Calendar Heatmap Matrix (`ISOWeek × DayShort`), KPI (`MTD Pass %`, `MoM Change (pp)`) |
| **4. Year-over-Year (YoY)** | Prove long-term growth | Line chart (`Rule Pass %` by `MonthShort`, Legend = `Year`), Waterfall/Bar (`YoY Change (pp)` by Activity), Table comparing `2027` vs `2028` vs `2029` |
| **5. Targets & Habits Deep-Dive** | Actual vs Rule details | Bar/Gauge (`Avg Actual Value` vs `Target Value`), Table (`Habit Current Streak`, `Habit Consistency Rank`, `Status Badge`), Slicers (`Category`, `Group`, `Active`) |

### Recommended Slicers (sync across pages!)
- **Year** (`Dim_Calendar[Year]`)
- **Month / Quarter** (`Dim_Calendar[MonthShort]` / `QuarterLabel`)
- **Activity Group** (`Core` / `Growth` / `Optional`)
- **Activity Name** (`Dim_Activities[ActivityName]`)

---

## 4. Daily Workflow (5 Seconds!)

1. Complete your habits in **`Quick_Tracker_App.html`** (PC or Android phone) or **`Lifetime_Growth_Tracker.xlsx`**.
2. Once a week (or anytime you want updated charts), click **Export Power BI CSV** in `Quick_Tracker_App.html` → overwrite `data/daily_log_fact.csv`.
3. In Power BI Desktop, click **Home → Refresh**. Every visual, streak, YoY & lifetime report updates instantly!
