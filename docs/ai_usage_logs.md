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


---

# Day 3 — Unit Economics and Business Question Analysis

## Scope of AI assistance

I used AI assistance to develop DuckDB SQL queries,
review financial calculations, construct independent
Pandas validation checks and investigate discrepancies
during implementation.

I reviewed the executed results against the official
business definitions, source datasets and existing
data quality audit.

The following entries document decisions that affected
the implementation or interpretation of the analysis.

## Judgment 1 — DuckDB connection handling

**Issue**

The initial AI-generated implementation used fetchone()
when retrieving the analytical timezone.

DuckDB subsequently raised a ResourceInUseException
during Parquet view registration because the connection
had an unfinished result.

**Decision**

I adopted the corrected implementation using fetchall()
for scalar queries and fully consumed pending results
before registering additional views.

**Verification**

All five M2 input views registered successfully and
their row counts reconciled with the Day 2 audit.

The M3 notebook subsequently executed successfully
from a fresh analytical environment.

**Evidence**

- [Unit economics notebook](../notebooks/02_unit_economics.ipynb)
- [Business questions notebook](../notebooks/03_business_questions.ipynb)

## Judgment 2 — Fixed night store cost allocation

**Issue**

The overall average fixed operating cost was ₹70.23
per night order.

Applying this network average uniformly would distort
individual store and city profitability.

**Decision**

I followed the official cost sheet and allocated ₹2,300
across the delivered orders belonging to each individual
store-night.

I independently aggregated complete calendar costs
when calculating network, city and store profitability.

This preserves fixed operating costs for zero-order
store-nights in aggregate calculations.

**Verification**

- Night-enabled stores: 16
- Operating nights: 56
- Store-nights: 896
- Zero-order store-nights: 0
- Expected fixed cost: ₹2,060,800.00
- Allocated fixed cost: ₹2,060,800.00
- Reconciliation difference: ₹0.00

**Evidence**

- [Store economics](../outputs/unit_economics/04_store_economics.csv)
- [M2 validation scorecard](../outputs/unit_economics/07_m2_validation_scorecard.csv)

## Judgment 3 — Refund treatment in financial metrics

**Issue**

Refunded GMV and contribution margin use different
financial definitions in the official business rules.

Introducing an additional refund deduction into the
specified net revenue formula would change the required
contribution calculation.

**Decision**

I calculated net GMV as gross GMV less refunds.

For contribution margin, I retained the official formula
of 22% of GMV after discounts plus the delivery fee.

Refunds remained attributed to the original delivered
orders for financial and period-level refund analysis.

**Verification**

The post-launch net GMV calculated by city reconciled
with the combined night and day net GMV.

Total post-launch net GMV was ₹95,121,024.41.

Night and day value-based refund rates were 2.72%
and 1.81%, respectively.

**Evidence**

- [Business configuration](../config/business_config.json)
- [City net GMV SQL](../sql/02_city_net_gmv.sql)
- [Refund rate SQL](../sql/09_refund_rate.sql)

## Judgment 4 — Financial calculation precision

**Issue**

Financial calculations involve fractional paise,
particularly when applying the 22% goods margin
and distributing fixed operating costs.

Intermediate rounding can introduce discrepancies
when aggregating thousands of orders.

**Decision**

I retained computational precision during financial
calculations and rounded values for presentation.

I independently reconstructed the financial components
using Pandas and the integer paise fields.

**Verification**

- Post-launch orders checked: 173,726
- Financial components checked per order: 7
- Individual financial comparisons: 1,216,082
- Mismatches outside tolerance: 0

The validation used an absolute tolerance of ₹0.000001
for individual financial comparisons.

**Evidence**

- [Financial validation](../outputs/unit_economics/06_financial_validation.csv)

## Judgment 5 — Profitability interpretation

**Finding**

Night delivery generated positive contribution of
₹48.71 per order before fixed store costs.

After including average fixed costs of ₹70.23 per
order, contribution declined to −₹21.52 per order.

Total night contribution was −₹631,513.43 over the
eight-week post-launch observation period.

**Decision**

I treated fixed-cost recovery and order density as
primary areas for further investigation.

The analysis distinguishes contribution margin under
the official cost model from company-wide net profit.

**Verification**

Current order density was 32.75 orders per store-night.
The estimated contribution break-even threshold was
47.22 orders per store-night.

Under unchanged average unit economics, the network
would require 12,965 additional orders, equivalent to
approximately 44.18% volume growth.

This represents a conditional scenario rather than
a demand forecast.

**Evidence**

- [Night and day economics](../outputs/unit_economics/01_night_vs_day_economics.csv)
- [Break-even analysis](../outputs/unit_economics/02_break_even_analysis.csv)

## Judgment 6 — Geographic and store-level interpretation

**Issue**

The city generating the largest total contribution loss
may differ from the city with the lowest contribution
per order.

**Decision**

I ranked cities by their unrounded contribution margin
per night order, following the exact wording of Q07.

I separately analysed total contribution and store-level
performance to support operational recommendations.

**Verification**

Hyderabad recorded the lowest contribution per order
at −₹52.14.

Gurugram recorded the largest total city contribution
loss at ₹265,379.95.

Only one of the sixteen enabled stores generated
positive contribution.

The strongest store, SBEN01, generated ₹636.62 in
total contribution across 56 operating nights.

I retained store closure and consolidation as potential
investigations because demand migration and avoidable
costs have not been established.

**Evidence**

- [City economics](../outputs/unit_economics/03_city_economics.csv)
- [Store economics](../outputs/unit_economics/04_store_economics.csv)
- [Store break-even analysis](../outputs/unit_economics/05_store_break_even.csv)

## Judgment 7 — Free-delivery experiment denominator

**Issue**

Restricting the experiment to customers who placed
night orders would exclude 33,032 assigned users.

This would change the official experiment metric and
introduce selection based on observed ordering behavior.

**Decision**

I retained all assigned customers using a LEFT JOIN
from experiment assignments to customer-level night
order counts.

Customers with no night orders received a count of zero.

The experiment comparison followed an intention-to-treat
approach using the original assignment groups.

**Verification**

| Metric | Free delivery | Control |
|---|---:|---:|
| Assigned users | 21,098 | 20,902 |
| Active night users | 4,542 | 4,426 |
| Zero-order users | 16,556 | 16,476 |
| Night orders | 15,754 | 13,589 |
| Orders per assigned user | 0.746706 | 0.650129 |

The observed relative lift was +14.8550%.

All 42,000 assigned customers and all 29,343
post-launch night orders were reconciled.

**Evidence**

- [Experiment SQL](../sql/12_free_delivery_experiment.sql)
- [Verified answer table](../outputs/business_questions/01_verified_answer_table.csv)

## Judgment 8 — Experiment lift and financial sustainability

**Finding**

The free-delivery group generated approximately 14.8550%
more night orders per assigned user than the control
group.

The observed activation rate difference was approximately
0.3531 percentage points.

**Decision**

I kept the measured ordering lift separate from the
financial break-even scenario.

Free delivery changes realized delivery-fee revenue,
while the existing break-even scenario assumes unchanged
average unit economics.

The observed lift alone is insufficient to establish
that a wider promotional rollout would improve
profitability.

Statistical uncertainty, assignment validity and
incremental contribution require further evaluation.

## Judgment 9 — Independent SQL validation

**Issue**

AI-generated queries can execute successfully while
using incorrect filters, financial definitions or
customer denominators.

**Decision**

I independently reproduced the twelve official business
answers using Pandas.

The validation reconstructed period classifications
from IST timestamps, mapped original rider costs,
recalculated financial metrics and inspected raw
source records for audit questions.

All exported SQL files were subsequently executed
using a fresh DuckDB connection.

**Verification**

| Validation measure | Result |
|---|---:|
| Official questions | 12 |
| Registered SQL queries | 12 |
| Independent Pandas checks | 32 |
| Failed checks | 0 |
| Exported SQL execution checks | 12 |
| Verified M3 CSV exports | 4 |

The SQL and Pandas implementations share underlying
source datasets and business assumptions. Their agreement
provides evidence of calculation consistency.

**Evidence**

- [Validation scorecard](../outputs/business_questions/02_validation_scorecard.csv)
- [Validation summary](../outputs/business_questions/03_validation_summary.csv)
- [Query registry](../outputs/business_questions/04_query_registry.csv)

## Verification at the End of Day 3

| Deliverable | Result |
|---|---|
| M2 financial validation | 24 of 24 passed |
| M2 CSV round-trip verification | 7 of 7 passed |
| Official business questions | 12 of 12 answered |
| Independent M3 validation | 32 of 32 passed |
| Exported question SQL execution | 12 of 12 passed |
| M3 CSV round-trip verification | 4 of 4 passed |

The completed analysis establishes negative night
contribution under the specified financial model.

Further analysis is required to establish the causal
and financial implications of promotional interventions
and operational changes.
