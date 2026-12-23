# Zippto Night Owl | AI usage and judgment log

I used ChatGPT and Codex to draft Python and SQL, suggest checks, interpret notebook output and help write this log. I ran the checks in the [data quality notebook](../notebooks/01_data_quality_audit.ipynb) and compared the results with the dataset definitions. This log covers setup and data preparation through Day 2.

## Day 1 — Project setup

AI helped me configure a Python 3.14 environment and suggested Git ignore rules. I checked the interpreter path, ran package imports and verified dependencies with `pip check`.

AI expected Git to ignore the raw files after I added `/Dataset/`. A clean working tree looked reassuring, but `git ls-files` showed all nine files were already tracked. I removed them from the index with `git rm -r --cached Dataset/`, checked that the local files remained and verified the ignore rule. Earlier commits still contain those files.

## Day 2 — Where AI was wrong

### Direct refund matching failed

AI initially assumed a refund and its delivery shared the same literal order ID. I tested that assumption against the raw records. **Zero of 10,128 refund rows matched.** A direct join would have missed every refund.

I inspected unmatched examples. The refund ID `O0306630-R` pointed to delivery `O0306630`. All 10,128 refund IDs ended in `-R`. I kept the source IDs and removed only that trailing suffix in a separate lookup key.

After deduplication and test exclusion, I validated a one-to-one join. All **10,005 refunds** matched deliveries, with zero customer, store or city mismatches. The joined table retained 316,981 deliveries and accounted for ₹3,374,553.45 in refunds.

Every refund was timestamped six hours after its order. That delay pushed 36 refunds into 23 November, beyond the last delivery date. I attributed refunds to the original order's local time so those amounts remained in the correct reporting period and hour band.

### The first duplicate count was incomplete

AI flagged 1,133 exact duplicate rows as a possible answer to Question 10. Grouping by order ID revealed 3,702 pairs. The other 2,569 pairs differed only in city, timestamp or source system.

I checked city labels against the store master and converted UTC timestamps to IST. All 3,702 pairs then agreed on every business field tested. I kept one row per original ID before linking refunds. **The final removal count was 3,702**, including 123 repeated refund rows.

[Duplicate counts by status](../outputs/audit/11_duplicate_reconciliation.csv) · [Cleaning reconciliation](../outputs/audit/03_cleaning_reconciliation.csv)

## Day 2 — Other decisions I checked

| AI-assisted check | Evidence and decision |
|---|---|
| Count UTC rows before filtering | 102,224 raw timestamps ended in `Z`. I converted those to Asia/Kolkata and assigned IST to local timestamps. All repeated IDs agreed after conversion. |
| Standardize city names | All 13 labels mapped consistently to four store cities. I corrected 102,359 raw rows. Counting each changed row once avoided counting `BLR` twice during capitalization and alias correction. |
| Exclude test activity | The test flag identified 870 deliveries and 30 cancellations after deduplication. No refunds linked to test deliveries. I excluded all 900 records. |
| Interpret missing promotions | All 259,991 deliveries without a code had zero discount. I preserved the source field and added `NO_PROMO` as a reporting category. |
| Check fixed store costs | I crossed 16 eligible stores with 56 nights. All 896 combinations had demand. At ₹2,300 each, the calendar reconciled to ₹2,060,800. The method also covers nights with no orders. |
| Preserve experiment coverage | All 42,000 registered customers had assignments. An orders-only analysis would omit 4,420 users with no post-launch deliveries. I retained the full assignment table for the experiment denominator. |

[Issue register](../outputs/audit/04_data_quality_issues.csv) · [Reference checks](../outputs/audit/07_reference_integrity.csv) · [Store calendar summary](../outputs/audit/08_city_store_audit.csv)

## Financial exception and limits

For 275 deliveries, refunds exceeded GMV after discounts by a combined ₹8,471.56. None exceeded gross GMV. The supplied definitions do not explain how promotional discounts are settled on refunds. I retained and flagged these records and used GMV minus recorded refunds for net GMV. The excess is an audit figure, not an additional deduction.

[Financial checks](../outputs/audit/09_financial_anomaly_audit.csv) · [Business definitions](../config/business_config.json)

## Verification at the end of Day 2

All [22 validation checks](../outputs/audit/05_validation_scorecard.csv) passed. I reloaded seven Parquet files and checked their values and data types against the original DataFrames. DuckDB reproduced the exported order count and the full-period financial totals.

| Delivered orders | Gross GMV | Refunds | Net GMV |
|---:|---:|---:|---:|
| 316,981 | ₹179,631,206.20 | ₹3,374,553.45 | ₹176,256,652.75 |

The DuckDB check tested the exported data. It shared the same cleaning logic, so it could not independently verify those assumptions. Profitability and the causal effect of free delivery remain open questions.
