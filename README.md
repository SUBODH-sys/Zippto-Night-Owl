# Zippto-Night-Owl

| Folder | Purpose |
|---|---|
| `Dataset/` | Original, untouched dataset |
| `notebooks/` | Exploration, cleaning and statistical analysis |
| `sql/` | SQL queries for all 12 business questions |
| `src/` | Reusable Python scripts |
| `dashboard/` | Interactive Streamlit dashboard |
| `reports/` | Final analytical report and CFO memo |
| `reports/figures/` | Exported charts and visualizations |
| `outputs/` | Generated analytical results |
| `docs/` | Methodology, assumptions and AI judgment log |
| `tests/` | Data validation and calculation tests |


---

## Project Overview

Zippto Night Owl evaluates the operational and financial
performance of a night delivery service operating between
00:00 and 04:00 IST.

The analysis investigates customer demand, delivery
performance, contribution economics, geographic
profitability and a free-delivery experiment.

| Project information | Details |
|---|---|
| Hackathon | India AI Open |
| Track | Data Analyst (Gen AI) |
| Participation | Individual |
| Reporting period | 3 August - 22 November 2026 |
| Night delivery launch | 28 September 2026 |
| Analytical timezone | Asia/Kolkata |

## Technology Stack

- Python 3.14.7
- Pandas 3.1.2
- DuckDB 2.0.1
- NumPy
- Jupyter Notebook
- VS Code

## Analytical Pipeline

| Stage | Notebook | Purpose |
|---|---|---|
| M1 | [Data quality audit](notebooks/01_data_quality_audit.ipynb) | Cleaning, reconciliation and analytical dataset preparation |
| M2 | [Unit economics](notebooks/02_unit_economics.ipynb) | Revenue, costs, profitability and break-even analysis |
| M3 | [Business questions](notebooks/03_business_questions.ipynb) | Twelve official SQL answers and independent validation |

## Key Findings

| Metric | Result |
|---|---:|
| Cleaned delivered orders | 316,981 |
| Post-launch delivered orders | 173,726 |
| Night delivered orders | 29,343 |
| Night order share | 16.89% |
| Night average order value | ₹475.08 |
| Day average order value | ₹575.30 |
| Night on-time delivery | 80.31% |
| Day on-time delivery | 66.58% |
| Night customer repeat rate | 85.72% |
| Night contribution per order | −₹21.52 |
| Day contribution per order | ₹97.17 |
| Total night contribution | −₹631,513.43 |
| Fixed cost recovery | 69.36% |
| Estimated break-even volume growth | 44.18% |
| Positive contribution stores | 1 of 16 |
| Free-delivery experiment order lift | +14.8550% |

## Business Interpretation

Night delivery generates positive contribution before
fixed store operating costs.

Observed order density is insufficient to recover the
full operating cost specified in the official cost sheet.

The analysis identifies substantial geographic differences.
Bengaluru operates closest to city-level contribution
break-even, while Hyderabad records the lowest contribution
per night order.

The free-delivery experiment shows higher observed
ordering frequency in the treatment group. Its incremental
profitability requires separate evaluation.

## Analytical Deliverables

### Data Quality

- [Data quality audit outputs](outputs/audit/)
- [Business configuration](config/business_config.json)

### Unit Economics

- [Night vs day economics](outputs/unit_economics/01_night_vs_day_economics.csv)
- [Break-even analysis](outputs/unit_economics/02_break_even_analysis.csv)
- [City economics](outputs/unit_economics/03_city_economics.csv)
- [Store economics](outputs/unit_economics/04_store_economics.csv)
- [Store break-even analysis](outputs/unit_economics/05_store_break_even.csv)
- [Financial validation](outputs/unit_economics/06_financial_validation.csv)
- [M2 validation scorecard](outputs/unit_economics/07_m2_validation_scorecard.csv)

### Business Questions

- [Verified answers and corresponding SQL](outputs/business_questions/01_verified_answer_table.csv)
- [Independent validation scorecard](outputs/business_questions/02_validation_scorecard.csv)
- [Question-level validation summary](outputs/business_questions/03_validation_summary.csv)
- [SQL query registry](outputs/business_questions/04_query_registry.csv)
- [Executable SQL files](sql/)

### AI Usage and Judgment

- [AI usage and analytical judgment log](docs/ai_usage_logs.md)

## Reproducibility

### 1. Prepare the environment

Open PowerShell in the project root.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt


```

### 2. Prepare the original dataset

Place the original hackathon dataset in the `Dataset/`
directory using the original filenames and source formats.

Required source files:

| File | Purpose |
|---|---|
| `orders.csv` | Raw order transactions |
| `customers.csv` | Customer reference data |
| `stores.csv` | Store and night eligibility data |
| `riders.csv` | Rider reference data |
| `experiment_assignment.csv` | Free-delivery experiment assignments |
| `cost_rider_by_hour.csv` | Hourly rider operating costs |
| `cost_sheet.json` | Official financial assumptions |
| `questions.md` | Official business questions |
| `README.md` | Source dataset documentation |

The original dataset is excluded from version control.

### 3. Execute the notebooks

Select the project virtual environment as the Jupyter
kernel and execute the notebooks in the following order.

1. `notebooks/01_data_quality_audit.ipynb`
2. `notebooks/02_unit_economics.ipynb`
3. `notebooks/03_business_questions.ipynb`

Run each notebook sequentially from a fresh kernel.

The first notebook generates the processed Parquet
datasets required by subsequent analytical stages.

Processed row-level datasets are excluded from version
control and regenerated through notebook execution.

### 4. Execute the SQL independently

Run `sql/00_setup_views.sql` from the project root
using DuckDB.

Execute the numbered SQL queries in the same database
connection after registering the source views.

Example using Python:

```python
from pathlib import Path
import duckdb

con = duckdb.connect(":memory:")

setup_sql = Path(
    "sql/00_setup_views.sql"
).read_text(encoding="utf-8")

con.execute(setup_sql).fetchall()

for sql_file in sorted(Path("sql").glob("*.sql")):

    if sql_file.name.startswith("00_"):
        continue

    query = sql_file.read_text(encoding="utf-8")

    print(sql_file.name)
    print(con.execute(query).df())

con.close()
```

## Validation Summary

| Validation | Result |
|---|---:|
| Data quality checks | 22/22 |
| Processed Parquet round-trip checks | 7/7 |
| Individual financial comparisons | 1,216,082 |
| Financial comparison mismatches | 0 |
| M2 final validation checks | 24/24 |
| M2 analytical CSV verification | 7/7 |
| M3 independent validation checks | 32/32 |
| Business SQL execution verification | 12/12 |
| M3 CSV verification | 4/4 |

## Analytical Limitations

- The post-launch observation period covers eight weeks.
- Break-even scenarios assume unchanged average unit economics.
- The contribution model includes costs specified in the
  official business cost sheet.
- Contribution margin does not represent company-wide
  accounting profit.
- Descriptive night-versus-day comparisons do not
  establish causality.
- Promotional order lift alone does not establish
  incremental profitability.