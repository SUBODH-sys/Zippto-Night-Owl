![Zippto Night Owl · India AI Open, Round 2 · Midnight delivery across four cities, 16 stores and eight weeks](docs/night_owl_banner.svg)

**[Open live dashboard](https://night-owl-dashboard.streamlit.app/)** · **[Read the 14-page report](reports/analytical_report.pdf)** · **[One-page CFO memo](reports/cfo_memo.pdf)** · **[12 answers with SQL](outputs/business_questions/01_verified_answer_table.csv)**

# Should Zippto expand midnight delivery?

**Restore the ₹25 delivery fee and pause expansion.** Customers placed 29,343 night orders in eight weeks. Each order contributed ₹48.71 after rider and packaging costs, but keeping stores open cost ₹70.23 per order. Only **one of 16 stores** covered its night operating costs.

| Night contribution | Contribution per night order | Store costs recovered | Extra volume needed to break even |
|---:|---:|---:|---:|
| **−₹6.32 lakh** | **−₹21.52** | **69.36%** | **44.18%** |

The [break-even estimate](outputs/unit_economics/02_break_even_analysis.csv) assumes unchanged fees, basket mix, costs and capacity. Restoring the fee changes that calculation. Run paid delivery for four weeks in Bengaluru and Mumbai, and review each shift in Hyderabad and Gurugram before renewing the full schedule. Those two cities accounted for [84% of the loss](outputs/unit_economics/03_city_economics.csv).

## Did free delivery build a habit?

The randomised trial included **42,000 assigned customers**, including 33,032 who never ordered at night. The waiver increased orders per customer by **14.85%**, but contribution before shared store costs fell by **₹12.48 per assigned customer** over eight weeks (95% confidence interval for the loss ₹10.80–₹14.16).

![Weekly order lift fell from 36.57% to approximately zero. The right panel shows the absolute difference in orders per assigned customer with 95% confidence intervals.](reports/figures/01_experiment_weekly_novelty.png)

The [incremental weekly order effect](outputs/experiment/10_novelty_analysis.csv) fell **66%** between the first and last four weeks. The waiver stayed active throughout the trial, so we cannot tell whether the habit would persist after customers started paying again.

## Try the dashboard in one minute

Open [Night Owl on Streamlit](https://night-owl-dashboard.streamlit.app/). If the app is asleep, select the wake-up button and allow it to start.

| Tab | Try this | What to look for |
|---|---|---|
| **Operations** | Leave Night, All weeks and All groups selected. Choose Bengaluru → SBEN01. | The city's overall loss of ₹1.77 per order hides a store earning ₹0.25 per order. Even that store lost money in three weeks. |
| **Free Delivery Experiment** | Compare the week 1 and week 8 lift, then inspect the confidence intervals. | The full trial stays fixed when sidebar filters change. Conversion and basket size were inconclusive. |
| **Ask the Data** | Reset to All Cities and All stores. Ask “How many orders in Hyderabad in week 8 for free delivery?” | With Night selected, the answer is **298**. The chat shows which filters it applied. |

## Evidence by requirement

**India AI Open · Data Analyst (Gen AI) · Individual submission**

Source period 3 August–22 November 2026. Launch 28 September. Night orders were placed from 00:00 inclusive to 04:00 exclusive IST.

| Requirement | Analysis | Evidence |
|---|---|---|
| M1 · Data quality | [Cleaning notebook](notebooks/01_data_quality_audit.ipynb) | [Issue register](outputs/audit/04_data_quality_issues.csv) · [340,249 raw rows to 316,981 deliveries](outputs/audit/03_cleaning_reconciliation.csv) |
| M2 · Unit economics | [Financial model](notebooks/02_unit_economics.ipynb) | [Night vs day](outputs/unit_economics/01_night_vs_day_economics.csv) · [City × hour band](outputs/unit_economics/08_city_hour_band_economics.csv) · [Store results](outputs/unit_economics/04_store_economics.csv) |
| M3 · Business questions | [Answer notebook](notebooks/03_business_questions.ipynb) | [12 answers and full query text](outputs/business_questions/01_verified_answer_table.csv) · [Executable SQL](sql/) |
| M4 · Experiment | [Customer-level analysis](notebooks/04_experiment_analysis.ipynb) | [Baseline balance](outputs/experiment/04_baseline_balance.csv) · [Effects and confidence intervals](outputs/experiment/06_treatment_effects.csv) |
| M5 · Dashboard | [Live app](https://night-owl-dashboard.streamlit.app/) | [Streamlit code](dashboard/app.py) · [Aggregate data preparation](src/prepare_dashboard_data.py) |
| M6 · CFO memo | [One-page PDF](reports/cfo_memo.pdf) | [Decision, evidence and risks](reports/cfo_memo.md) |
| M7 · AI judgment | [AI usage and judgment log](docs/ai_usage_logs.md) | A direct ID join missed every refund. Removing the trailing `-R` in a lookup key matched all 10,005 eligible refunds. |

## Bonus analyses

| Question | Finding | Reproduce |
|---|---|---|
| Do night users order more during the day? | **3.439 vs 3.437** daytime orders per customer (p = 0.960). Customers chose when to order, so the comparison cannot establish displacement. | [Notebook](notebooks/05_daytime_demand.ipynb) · [Tests](outputs/bonus/02_daytime_comparisons.csv) |
| How many deliveries should stores plan for? | **14,152 night orders** for 23 November–20 December 2026 under unchanged fees and capacity. Only one backtest covered all four weeks. | [Forecast notebook](notebooks/06_night_demand_forecast.ipynb) · [Backtest](outputs/bonus/03_night_backtest.csv) · [Forecast](outputs/bonus/04_night_forecast.csv) |
| Can a judge query the data? | The rule-based chat answers supported questions from aggregates, explains scope and needs no API key. | [Chat logic](dashboard/owl_chat.py) · [Regression tests](tests/test_dashboard_chat.py) |

## Reproduce the results

The [full report source](reports/analytical_report.md) includes methods, assumptions and limitations. Run the PowerShell examples from the repository root. The two dependency files pin different PyArrow versions, so use separate environments.

<details>
<summary><strong>Run the dashboard and chat tests with the committed aggregates</strong></summary>

The app reads [aggregate Parquet files](dashboard/data/), [experiment exports](outputs/experiment/) and [bonus results](outputs/bonus/). No raw orders or credentials are required.

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r dashboard/requirements.txt
.\venv\Scripts\python.exe tests/test_dashboard_chat.py
.\venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

The test covers 14 prompts, sidebar selection, history length and chat reset.

</details>

<details>
<summary><strong>Rebuild all six notebooks from the original dataset</strong></summary>

Use Windows, Python 3.14 and VS Code Jupyter. Extract the [official v1.1 archive](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) directly into `Dataset/` with the original filenames. The current checkout excludes the raw files and local processed records.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

1. Select the `.venv` Jupyter kernel. Run [notebooks](notebooks/) **01 through 05** in order, each from a fresh kernel. Notebook 01 creates the processed Parquet files. Notebook 04 uses seed 42 for 10,000 bootstrap samples.
2. Run `.\.venv\Scripts\python.exe src/prepare_dashboard_data.py` in PowerShell to rebuild the daily aggregates, store calendar and repeat rates.
3. Run **06** to backtest the forecast using the refreshed daily aggregates.
4. Compare the regenerated results with the [saved outputs](outputs/). The dashboard reads these results on startup.

</details>

<details>
<summary><strong>Rerun the 12 DuckDB queries and inspect the checks</strong></summary>

After notebook 01, run this Python block from the repository root using the analysis environment. The setup reads both `Dataset/orders.csv` and the processed Parquet files.

```python
from pathlib import Path
import duckdb

with duckdb.connect() as con:
    for path in sorted(Path("sql").glob("*.sql")):
        result = con.execute(path.read_text(encoding="utf-8"))
        if not path.name.startswith("00_"):
            print(path.stem, result.df())
```

| Saved scorecard | Checks passed |
|---|---:|
| [Data quality](outputs/audit/05_validation_scorecard.csv) | 22/22 |
| [Unit economics](outputs/unit_economics/07_m2_validation_scorecard.csv) | 24/24 |
| [SQL and Pandas comparisons](outputs/business_questions/02_validation_scorecard.csv) | 32/32 |
| [Experiment](outputs/experiment/11_m4_validation_scorecard.csv) | 30/30 |

The SQL and Pandas checks share the cleaned inputs. Agreement verifies calculation consistency but cannot rule out a shared cleaning error.

</details>
