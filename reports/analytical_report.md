# Zippto Night Owl | Should midnight delivery expand?

**India AI Open · Round 2 · Data Analyst (Gen AI)**  
Individual submission · 3 August–22 November 2026 · All times in IST

[Live dashboard](https://night-owl-dashboard.streamlit.app/) · [One-page CFO memo](cfo_memo.pdf) · [Verified answers and SQL](../outputs/business_questions/01_verified_answer_table.csv)

## 1. Executive summary

**Restore the ₹25 night delivery fee and pause expansion.** In the first eight weeks, Zippto delivered 29,343 night orders. Those orders covered 69.36% of overnight store costs, leaving a **₹6.32 lakh contribution loss**. The randomised fee waiver increased order volume but reduced contribution per assigned customer.

### What drove the shortfall?

From 28 September to 22 November, orders placed between midnight and 4 AM accounted for 16.89% of delivered orders. Each night order generated ₹113.71 in net revenue under the supplied cost model. Rider and packaging costs consumed ₹65.00, leaving ₹48.71 to cover ₹70.23 in overnight store costs per order.

| Post-launch performance | Night | Day |
|---|---:|---:|
| Delivered orders | 29,343 | 144,383 |
| Average order value | ₹475.08 | ₹575.30 |
| Delivered within the promised time | 80.31% | 66.58% |
| Contribution per order | −₹21.52 | ₹97.17 |

Only one of 16 night stores covered its operating costs. Hyderabad and Gurugram accounted for 84% of the total night loss. Bengaluru came closest to breaking even at a loss of ₹1.77 per order. These figures describe the observed service under the supplied cost model. Closing a shift would save only the costs Zippto could actually avoid.

### Did free delivery build a habit?

Among 42,000 randomly assigned customers, free delivery increased night orders per customer from 0.650 to 0.747 **(+14.85%)**. The extra orders did not offset the fees waived. Contribution before shared store costs fell by **₹12.48 per assigned customer** over eight weeks (95% confidence interval for the loss, ₹10.80–₹14.16).

Although 85.72% of night customers ordered at least twice, that rate excludes customers who never ordered at night. The experiment included them. It found no clear increase in the share placing a first night order, and the additional weekly orders per assigned customer fell by 66% between the first and last four weeks. The waiver remained active throughout, so the trial cannot establish whether customers would keep ordering after fees returned.

### Proposed four-week review

Continue paid night delivery in Bengaluru and Mumbai while reviewing individual shifts in Hyderabad and Gurugram. Track contribution across both day and night to detect displaced orders. Expand only where paid demand covers the full overnight schedule. Shorten shifts only where avoidable savings exceed the contribution those shifts generate.

**Supporting analysis** · [Unit economics](../outputs/unit_economics/01_night_vs_day_economics.csv) · [City results](../outputs/unit_economics/03_city_economics.csv) · [Store results](../outputs/unit_economics/04_store_economics.csv) · [Treatment effects](../outputs/experiment/06_treatment_effects.csv) · [Weekly effect test](../outputs/experiment/10_novelty_analysis.csv)

## 2. Data quality and methodology

The 16-week transaction file contained **340,249 rows**. After cleaning, **316,981 unique delivered orders** remained. Each delivery carries its associated refund, if any. This keeps order counts and basket values tied to purchases while preserving the amount returned to customers.

### From raw transactions to delivered orders

| Processing step | Rows before | Rows removed or merged | Rows after |
|---|---:|---:|---:|
| Keep one record per validated transaction ID | 340,249 | 3,702 | 336,547 |
| Exclude flagged tests (870 deliveries and 30 cancellations) | 336,547 | 900 | 335,647 |
| Exclude remaining cancellations | 335,647 | 8,661 | 326,986 |
| Merge negative refund rows into their original deliveries | 326,986 | 10,005 | 316,981 |

The table counts each row once. The quality issues below overlap, so their counts cannot be added to the exclusions.

### Decisions that affected the results

**Local time and city.** The audit converted 102,224 UTC timestamps to Asia/Kolkata and treated local timestamps as IST. A purchase at 19:00 UTC falls at 00:30 IST the following day, which can change both its reporting week and its night classification. The store reference resolved 13 city labels to four cities, correcting 102,359 raw rows.

**Duplicates.** An exact-row check identified only 1,133 redundant rows. Another 2,569 pairs differed in city spelling, timestamp representation or source system. After normalisation, the business fields agreed within each pair. Removing one copy per ID eliminated 3,477 duplicate deliveries, 123 refunds and 102 cancellations.

**Refunds.** Removing the trailing `-R` from a separate lookup key linked all 10,005 eligible refunds one-to-one to deliveries. Customer, store and city matched in every case. Net GMV subtracts the recorded refund from gross GMV. Using the original order time kept 36 refunds recorded after 22 November in the correct period. In 275 cases, refunds exceeded discounted GMV but stayed within gross GMV. The audit retained and flagged them because the cost sheet does not specify how to settle promotional discounts on refunds.

**Missing values.** All 18,921 missing delivery times belonged to cancellations or refunds. Of 280,899 raw rows without a promotion code, 259,991 remained among valid deliveries. Each had zero discount and received the reporting label `NO_PROMO`. Refund timestamps stayed blank for the 306,976 deliveries without a refund.

### Which records count in each analysis?

| Analysis | Population and calculation |
|---|---|
| Operations | The eight weeks from 28 September contained 173,726 deliveries. Orders placed from 00:00 inclusive to 04:00 exclusive IST counted as night (29,343). The remaining 144,383 counted as day. |
| Store economics | The calendar charged ₹2,300 per eligible store per night across 16 stores and 56 nights. All 896 store-nights had orders. Building the calendar independently ensures an empty night would still incur the charge. |
| Repeat rate | Among customers with at least one delivered night order, count the share with two or more. |
| Fee experiment | Compare customers by original assignment. All 42,000 customers count, including 33,032 with no night orders. The eight weeks before launch provide the baseline for comparing groups. |

All **22 audit checks passed**, including unique delivery IDs, reference matches, timestamp coverage and financial reconciliation. The checks establish internal consistency. The day–night comparison remains descriptive because customers chose when to order. Random assignment supports a causal interpretation of the fee waiver.

[Audit notebook](../notebooks/01_data_quality_audit.ipynb) · [Row reconciliation](../outputs/audit/03_cleaning_reconciliation.csv) · [Issue register](../outputs/audit/04_data_quality_issues.csv) · [Validation scorecard](../outputs/audit/05_validation_scorecard.csv) · [Experiment population](../outputs/experiment/05_experiment_group_summary.csv)

## 3. Unit economics and profitability

**Night delivery lost ₹21.52 per order after store costs.** Each delivery contributed ₹48.71 towards the ₹2,300 cost of opening a store for the night. At the observed volume of 32.75 orders per store-night, that covered 69.36% of the bill.

### From basket value to contribution

The cost sheet gives Zippto 22% of GMV after discounts, plus the delivery fee collected. Rider cost depends on the order hour. Packaging costs ₹7 per delivery. The model deducts refunds when reporting net GMV and follows the separate cost-sheet formula for contribution.

| Average per delivered order, 28 September–22 November | Night | Day |
|---|---:|---:|
| Basket value (GMV) | ₹475.08 | ₹575.30 |
| Less discount | ₹10.84 | ₹11.73 |
| Goods margin at 22% of discounted GMV | ₹102.13 | ₹123.99 |
| Plus delivery fee collected | ₹11.58 | ₹15.00 |
| **Net revenue** | **₹113.71** | **₹138.99** |
| Less rider cost | ₹58.00 | ₹34.81 |
| Less packaging | ₹7.00 | ₹7.00 |
| **Contribution before night store costs** | **₹48.71** | **₹97.17** |
| Less night store cost | ₹70.23 | ₹0.00 |
| **Contribution per order** | **−₹21.52** | **₹97.17** |

Totals use unrounded values. The model charges only the incremental night store cost. The daytime figure therefore excludes ordinary store overhead. Both figures measure contribution under the supplied cost sheet, rather than company-wide profit.

### Why the cities differed

Each city operated 224 store-nights. Hyderabad earned slightly more per order before store costs than Bengaluru, yet handled roughly half as many orders per store-night. Spreading the same nightly cost across fewer deliveries explains most of the gap.

| City | Night orders | Orders per store-night | Night contribution before store costs per order | Night contribution per order | Day contribution per order |
|---|---:|---:|---:|---:|---:|
| Bengaluru | 10,070 | 44.96 | ₹49.39 | −₹1.77 | ₹96.98 |
| Mumbai | 8,973 | 40.06 | ₹48.01 | −₹9.41 | ₹97.14 |
| Gurugram | 5,239 | 23.39 | ₹47.68 | −₹50.65 | ₹97.63 |
| Hyderabad | 5,061 | 22.59 | ₹49.65 | −₹52.14 | ₹97.14 |

Hyderabad lost the most per order. Gurugram recorded the largest total loss (₹2,65,380). Only Bengaluru store **SBEN01** covered its night costs, with ₹636.62 left over across all 56 nights. That narrow surplus gives little protection against a fall in demand.

### What would it take to break even?

Across the network, ₹14,29,286.57 in contribution before store costs fell short of the ₹20,60,800 operating bill by **₹6,31,513.43**. At the observed contribution per order, break-even requires an average of **47.22 orders per store-night**, up from 32.75. Across 896 store-nights, that means 42,308 deliveries, or **12,965 additional orders (+44.18%)**.

This scenario assumes unchanged fees, basket mix, costs and capacity. A promotion that lowers contribution per order raises the volume needed to break even. The fee experiment therefore evaluates both orders and contribution per assigned customer.

[Financial model](../notebooks/02_unit_economics.ipynb) · [Day and night totals](../outputs/unit_economics/01_night_vs_day_economics.csv) · [City and hour bands](../outputs/unit_economics/08_city_hour_band_economics.csv) · [Store economics](../outputs/unit_economics/04_store_economics.csv) · [Break-even calculation](../outputs/unit_economics/02_break_even_analysis.csv)

## 4. The 12 business questions

Each question number links to its executable SQL. The [complete answer table](../outputs/business_questions/01_verified_answer_table.csv) pairs each answer with the full query text. To reproduce the results, run the [DuckDB setup](../sql/00_setup_views.sql) first and execute the queries in the same session.

Unless stated otherwise, answers cover cleaned deliveries from 28 September through 22 November 2026. Night starts at midnight and ends just before 4 AM IST, based on when the customer placed the order.

| SQL | Business question | Verified answer |
|---|---|---|
| [Q01](../sql/01_delivered_orders.sql) | How many delivered orders remained after cleaning all 16 weeks? | **316,981** |
| [Q02](../sql/02_city_net_gmv.sql) | How did cities rank by net GMV after refunds? | 1. Bengaluru ₹32,123,771.74<br>2. Mumbai ₹29,164,027.49<br>3. Gurugram ₹17,017,372.66<br>4. Hyderabad ₹16,815,852.52 |
| [Q03](../sql/03_night_order_share.sql) | What share of delivered orders came at night? | **16.89%** (29,343 of 173,726) |
| [Q04](../sql/04_average_order_value.sql) | What was average GMV per delivered order? | Night ₹475.08 · Day ₹575.30 |
| [Q05](../sql/05_on_time_delivery.sql) | What percentage arrived within the promised minutes? | Night 80.31% · Day 66.58% |
| [Q06](../sql/06_contribution_margin.sql) | What was contribution per order after discounts, rider and packaging costs, and all eligible night store costs, including nights with no orders? | Night **−₹21.52** · Day **₹97.17** |
| [Q07](../sql/07_lowest_city_margin.sql) | Which city had the lowest contribution per night order? | Hyderabad, **−₹52.14** |
| [Q08](../sql/08_night_repeat_rate.sql) | Of customers who ordered at night, what percentage placed at least two night orders? | **85.72%** (7,687 of 8,968) |
| [Q09](../sql/09_refund_rate.sql) | What percentage of GMV was refunded? | Night 2.72% · Day 1.81% |
| [Q10](../sql/10_duplicate_orders.sql) | How many duplicate rows were removed from the full file? | **3,702** |
| [Q11](../sql/11_utc_timestamps.sql) | How many raw rows had UTC timestamps? | **102,224** |
| [Q12](../sql/12_free_delivery_experiment.sql) | How many night orders did each group place per assigned customer, and what was the lift over control? | Free delivery 0.746706<br>Control 0.650129<br>Lift **+14.8550%** |

**Why Q08 and Q12 use different denominators.** Q08 measures repeat purchasing among the 8,968 customers who ordered at night. Q12 includes all 42,000 assigned customers, including 33,032 with zero night orders. Only the second comparison preserves the original random assignment. The lift uses unrounded group averages.

The [validation summary](../outputs/business_questions/03_validation_summary.csv) records 32 passing comparisons between SQL and Pandas. Both implementations use the same cleaned data and business definitions.

## 5. Free delivery experiment

**Waiving the ₹25 fee increased night orders by 14.85% per assigned customer but reduced contribution by 30.96%.** Over eight weeks, the control group generated ₹16.25 in delivery fees per assigned customer. In the free-delivery group, goods margin after rider and packaging costs improved by only ₹3.78 per customer. The resulting shortfall was **₹12.48 per assigned customer**, calculated before rounding.

### Were the groups comparable?

Zippto assigned 21,098 customers to free delivery and 20,902 to control on 28 September. Each customer appeared once. The split was consistent with 50:50 allocation (chi-square p = 0.339). Across eight pre-launch measures covering city, tenure, purchase activity, order count and spending, the largest absolute standardised mean difference was 0.031, below the 0.10 screening threshold. These checks found no material imbalance in the observed characteristics.

The analysis kept customers in their assigned groups, including those with zero night orders. Conversion means at least one delivered night order during the trial. Frequency counts all delivered night orders per assigned customer.

### What changed over eight weeks?

| Night outcome | Control | Free delivery | Change | 95% CI for change | p-value |
|---|---:|---:|---:|---:|---:|
| Conversion | 21.18% | 21.53% | +0.35 pp | −0.43 to +1.14 pp | 0.3773 |
| Orders per assigned customer | 0.6501 | 0.7467 | +0.0966 | +0.0670 to +0.1262 | <0.001 |
| Average order value | ₹474.54 | ₹475.54 | +₹0.99 | −₹4.29 to +₹6.19 | 0.7081 |
| Contribution per assigned customer | ₹40.30 | ₹27.82 | −₹12.48 | −₹14.16 to −₹10.80 | <0.001 |
| Contribution per order | ₹61.99 | ₹37.26 | −₹24.73 | −₹25.87 to −₹23.59 | <0.001 |

Changes equal free delivery minus control, using unrounded estimates. “pp” means percentage points. Both contribution measures exclude shared store costs because the comparison assumes the same operating schedule under either fee policy. Section 3 includes those costs when assessing the service as a whole.

The increase amounted to about **97 additional night orders per 1,000 assigned customers**. The conversion and basket-value intervals both include zero. The evidence therefore leaves open how much of the volume gain came from attracting new night customers. Comparing repeat orders only among buyers would select customers based on behaviour the offer itself could change.

### Did the initial lift last?

![Weekly night order lift fell from 36.57% in week 1 to approximately zero in week 8. The second panel shows absolute effects and 95% confidence intervals.](figures/01_experiment_weekly_novelty.png)

Weekly lift fell from +36.57% in week 1 to −0.03% in week 8. To test the trend beyond those two endpoints, the analysis calculated each customer's change in average weekly orders from weeks 1–4 to weeks 5–8, then compared those changes across groups.

The offer generated 0.0180 extra weekly orders per assigned customer in the first half and 0.0061 in the second, a **66% decline**. The change was −0.0119 orders (95% CI −0.0159 to −0.0079, p < 0.001). The weekly contribution disadvantage widened from ₹1.30 to ₹1.82 per customer. Demand weakened while the waiver was still available. Whether customers would keep ordering once fees returned remains unknown.

**Statistical methods.** The customer was the unit of inference. Conversion used a two-proportion Z-test and a Newcombe interval. Frequency, contribution per customer and early-to-late changes used Welch’s t-tests. For the two per-order ratios, customer-level delta-method tests accounted for repeat orders. The AOV interval used 10,000 bootstrap samples of customers within each group. All tests were two-sided with unadjusted p-values. Individual weekly comparisons are exploratory.

[Experiment notebook](../notebooks/04_experiment_analysis.ipynb) · [Assignment check](../outputs/experiment/03_sample_ratio_mismatch.csv) · [Baseline balance](../outputs/experiment/04_baseline_balance.csv) · [Treatment estimates](../outputs/experiment/06_treatment_effects.csv) · [Financial breakdown](../outputs/experiment/07_financial_summary.csv) · [Weekly estimates](../outputs/experiment/09_weekly_treatment_effects.csv) · [Early vs late test](../outputs/experiment/10_novelty_analysis.csv)

## 6. Dashboard insights

**Even the only profitable night store lost money in three of eight weeks.** In the [live dashboard](https://night-owl-dashboard.streamlit.app/), select **Operations → Night → All weeks → All groups**. Choose Bengaluru and store SBEN01, then switch to Hyderabad and SHYD02 to compare the highest and lowest night contribution per order.

### Similar delivery performance, different economics

| Eight-week night results | Bengaluru · SBEN01 | Hyderabad · SHYD02 |
|---|---:|---:|
| Delivered orders | 2,588 | 1,240 |
| Orders per store-night | 46.21 | 22.14 |
| On-time delivery | 81.26% | 81.13% |
| Night store cost per order | ₹49.77 | ₹103.87 |
| Contribution per order | +₹0.25 | −₹54.05 |
| Total contribution | +₹636.62 | −₹67,020.58 |
| Weeks with positive contribution | 5 of 8 | 0 of 8 |

Both stores delivered about 81% of orders on time and incurred ₹1,28,800 each in night store costs. SBEN01 handled more than twice as many orders. The resulting ₹54.10 difference in store cost per order explains almost the entire ₹54.30 contribution gap. This comparison points to order volume as the first thing to investigate before changing delivery operations.

### Check whether the surplus persists

With SBEN01 selected, switch the week filter from week 1 to week 4. Total contribution moved from **+₹3,611.88 to −₹2,608.72**. Weeks 5 and 7 also recorded losses. A four-week review should track weekly contribution alongside the full-period total before treating this store as a model for expansion.

### Reading the filters

The six Operations cards recalculate orders, GMV, average order value, contribution per order, repeat rate and on-time delivery for the selected city, hour band, week, experiment group and store. Repeat rate counts customers who ordered at least twice **within the selection**. Someone who ordered once in each of two weeks counts as a repeat customer across both weeks but in neither week alone.

The city benchmark retains all four cities and highlights the selected market in orange. Filtering to one experiment group allocates shared night costs by its share of assigned customers. For the fee decision, use **Free Delivery Experiment**. That tab keeps all 42,000 assigned customers and measures the change in contribution before shared costs, regardless of sidebar selections.

[Store results](../outputs/unit_economics/04_store_economics.csv) · [Dashboard calculations](../dashboard/app.py) · [Data preparation](../src/prepare_dashboard_data.py)

## 7. Strategic recommendations

**Restore the ₹25 night delivery fee and pause expansion.** The randomised trial supports ending the blanket waiver. Even the upper end of the 95% confidence interval implies a contribution loss of ₹10.80 per assigned customer over eight weeks. The trial tested pricing. Deciding whether to shorten a shift requires separate evidence about staffing costs and where customers would take their orders.

### Proposed four-week operating review

| Market | Action | Evidence to collect |
|---|---|---|
| Bengaluru | Keep the current night schedule with paid delivery. Review SBEN01 and the other three stores separately. | Check whether the small surplus at SBEN01 persists and whether the other stores cover their own schedules. |
| Mumbai | Test paid delivery for four weeks without adding stores. | Measure whether higher fee revenue offsets any decline in orders and closes the observed ₹9.41 loss per delivery. |
| Hyderabad and Gurugram | Review each overnight shift before renewing the full schedule. Start with SHYD02, which lost money in all eight weeks. | Confirm which staffing costs would disappear if hours changed. Estimate how many orders would move to nearby stores or daytime slots. |

### How to make the decision at week four

**Finance** should compare each store’s contribution after rider and packaging costs with its full night operating bill. At ₹2,300 per night, a store open for 28 nights must generate **₹64,400** before fixed costs to break even. Recalculate the required order volume using the actual contribution per paid order. The 47.22 orders per store-night in Section 3 reflect the original mix of paid and waived fees.

**Operations** should review weekly results alongside the four-week total. Consider expansion only where paid orders cover the full schedule and the result holds up across weeks. For a loss-making shift, shorten hours only if confirmed savings exceed the contribution that would be lost after allowing for orders fulfilled elsewhere. Track on-time delivery and refunds at neighbouring stores to catch service deterioration.

**Growth** should follow both original assignment groups after fees return. Compare repeat ordering and combined day and night contribution per originally assigned customer, including customers who stop ordering. This follow-up would test whether the initial offer left a lasting benefit. Any future targeted waiver should have a randomised control group and use incremental contribution per assigned customer as its primary outcome.

[CFO decision memo](cfo_memo.pdf) · [Store break-even estimates](../outputs/unit_economics/05_store_break_even.csv) · [Experiment results](../outputs/experiment/06_treatment_effects.csv)

## 8. AI judgment and limitations

I used ChatGPT and Codex to draft Python and SQL, design statistical checks, build the dashboard and prepare this report and the CFO memo. Codex also edited files and ran tests directly. I ran the notebooks in VS Code, examined discrepancies against the source records and reviewed the recommendations.

### Where an AI assumption failed

AI suggested matching refunds to deliveries by their original order IDs. **The direct join matched zero of 10,128 raw refund rows.** For example, refund `O0306630-R` referred to delivery `O0306630`. Using the failed join would have overstated net GMV and understated the refund rate.

I preserved the original IDs and removed the trailing `-R` only in a lookup key. After deduplication and test exclusions, all 10,005 eligible refunds matched exactly one delivery. Customer, store and city agreed for every match. The corrected join accounted for ₹33,74,553.45 in refunds across 16 weeks without changing the count of 316,981 deliveries.

### How I checked the decision

The SQL answers passed 32 comparisons with a separate Pandas implementation. Both used the same cleaned records, so agreement alone could not reveal a shared cleaning error. The refund check above went back to the raw IDs.

For the promotion, I checked which customers entered the comparison and which costs could change. Keeping the 33,032 customers with zero night orders preserved the original assignment groups. Measuring contribution per assigned customer captured both the extra orders and the fees waived. That changed the business interpretation of the 14.85% lift. The promotion increased orders while reducing contribution by ₹12.48 per assigned customer.

### What remains uncertain

| Decision | Limit of the evidence |
|---|---|
| Will customers keep ordering? | The eight-week trial ended with the waiver still active. The decline in lift is consistent with fading novelty, but the data cannot show retention after fees return. Individual weekly tests are exploratory because the analysis did not adjust for multiple comparisons. |
| Would shorter hours save money? | Zippto randomised the fee offer, not store schedules. The ₹2,300 nightly charge measures the cost assigned to a shift. Actual savings depend on staffing commitments and how many orders move to another store or time. |
| Would more orders close the gap? | The 44.18% growth scenario holds contribution per order and capacity constant. Discounts, extra rider costs or a change in basket size would alter the break-even volume. |

[AI usage and judgment log](../docs/ai_usage_logs.md) · [Cleaning audit](../notebooks/01_data_quality_audit.ipynb) · [SQL and Pandas checks](../outputs/business_questions/02_validation_scorecard.csv) · [Experiment checks](../outputs/experiment/11_m4_validation_scorecard.csv)

## 9. Bonus analysis

### Do night users order more during the day?

**Daytime ordering was nearly identical.** Over the eight weeks after launch, night users averaged 3.439 daytime deliveries and other registered customers averaged 3.437. The gap was +0.002 orders per customer (95% CI −0.069 to +0.073, p = 0.960).

| Group defined by post-launch behaviour | Customers | Day orders per customer before launch | Day orders per customer after launch |
|---|---:|---:|---:|
| At least one night order | 8,968 | 3.454 | 3.439 |
| No night orders | 33,032 | 3.399 | 3.437 |

Both periods span eight weeks and include customers with no daytime deliveries. Comparing each customer's change across groups gave a difference of −0.053 orders (95% CI −0.114 to +0.008). Restricting the post-launch comparison to daytime buyers also gave a small gap (+0.016 orders, p = 0.662).

Customers chose whether to use night delivery. These comparisons give little support for counting additional daytime orders in the business case, but cannot establish whether night delivery displaced daytime purchases.

[Customer comparison notebook](../notebooks/05_daytime_demand.ipynb) · [Group totals](../outputs/bonus/01_daytime_cohorts.csv) · [Welch tests and confidence intervals](../outputs/bonus/02_daytime_comparisons.csv)

### Four-week night demand forecast

Using data through 22 November 2026, the baseline for **23 November–20 December is 14,152 delivered night orders** across all four cities. It holds the latest observed volume at 3,538 for each week ending 29 November, 6 December, 13 December and 20 December. This assumes the existing store schedule, capacity and fee waiver continue.

![Observed weekly deliveries and the four-week baseline. Shading shows the recent range of weekly orders.](figures/02_night_forecast.png)

At the end of each of weeks 4–7, the analysis used only data available then to predict up to four subsequent weeks. Across ten overlapping forecasts, repeating the latest week produced a mean absolute error of 45.4 orders, compared with 67.3 for the two-week average and 122.8 for the four-week average. Only one forecast covered the full four-week horizon. These scores help select a baseline but provide limited evidence of future accuracy.

Recent weekly volumes ranged from 3,538 to 3,637. The shading shows historical variation, not a prediction interval. Under the current 16-store schedule the baseline implies 31.59 orders per store-night, below the 47.22 break-even benchmark in Section 3. If Zippto restores the fee, update both demand and contribution per order using paid-delivery results.

[Forecast notebook](../notebooks/06_night_demand_forecast.ipynb) · [Backtest](../outputs/bonus/03_night_backtest.csv) · [Weekly forecast](../outputs/bonus/04_night_forecast.csv)

### Ask the Data

The **Ask the Data** tab answers short questions using aggregate files and predefined calculation rules. Each operational question starts with the current sidebar filters. A named city, store, week or group can override those filters. The response shows the scope used. Chat history displays the last ten exchanges and does not supply filters for a new question.

| Example question | Verified response |
|---|---|
| How many orders in Hyderabad in week 8 for free delivery? | 298 delivered orders with Night selected |
| Did free delivery work? | Orders per assigned customer rose 14.85%, while contribution before shared costs fell ₹12.48 per assigned customer. |
| Forecast the next four weeks | 14,152 delivered night orders across all four cities under unchanged conditions. |

The chat uses a limited vocabulary and requires no external model or API key. During testing, a request for Delhi initially returned the network total. The revised parser asks for clarification on unfamiliar terms and explains that a Mumbai-only forecast is unavailable. The [chat tests](../tests/test_dashboard_chat.py) cover 14 prompts, filter behaviour, history length and clearing the conversation.

[Chat implementation](../dashboard/owl_chat.py)

## 10. References and reproducibility

### Data and evidence

India AI Open supplied the [Zippto Night Owl v1.1 dataset](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) for Round 2, Data Analyst (Gen AI). The archive’s `questions.md` defines the 12 measures and reporting windows. The files `cost_sheet.json` and `cost_rider_by_hour.csv` define the contribution model. The four-week forecast uses observations through 22 November 2026.

The [GitHub checkpoint 529e0fd](https://github.com/SUBODH-sys/Zippto-Night-Owl/tree/529e0fd9c4fe571d0096360a4af8e6f26c5aba29) contains the analysis code, saved notebook outputs, dashboard inputs and tests. The [answer table](../outputs/business_questions/01_verified_answer_table.csv) includes the SQL for every answer. The [AI judgment log](../docs/ai_usage_logs.md) records corrections and limitations. The [CFO memo](cfo_memo.pdf) summarises the decision.

### Inspect the results without the raw files

Open the [public dashboard](https://night-owl-dashboard.streamlit.app/) and allow time for Streamlit to wake if prompted. With the default Night filters, Operations should show 29,343 orders and −₹21.52 contribution per order. In Ask the Data, “Forecast the next four weeks” should return 14,152 deliveries.

To run the app locally from the repository root, use PowerShell and the committed aggregates. The dashboard and analysis requirements pin different PyArrow versions, so use separate environments.

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r dashboard/requirements.txt
.\venv\Scripts\python.exe tests/test_dashboard_chat.py
.\venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

### Rebuild from source

Extract the nine original files directly into `Dataset/` with their original names. For the Windows analysis environment, use Python 3.14 and the [root requirements](../requirements.txt). Run the following from the repository root in a separate PowerShell terminal.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

In VS Code Jupyter, select the `.venv` kernel and run each notebook from a fresh kernel. Follow this order to regenerate the inputs used by later steps.

| Order | Run | Expected result |
|---|---|---|
| 1 | [01 Data quality](../notebooks/01_data_quality_audit.ipynb) | 316,981 delivered orders and seven local Parquet files in `outputs/processed/` |
| 2 | [02 Unit economics](../notebooks/02_unit_economics.ipynb) | ₹6,31,513.43 night contribution loss and eight city-band combinations |
| 3 | [03 Business questions](../notebooks/03_business_questions.ipynb) | 12 SQL answers and 32 Pandas comparisons |
| 4 | [04 Experiment](../notebooks/04_experiment_analysis.ipynb) | 42,000 assigned customers and 10,000 AOV bootstrap samples using seed 42 |
| 5 | [05 Daytime demand](../notebooks/05_daytime_demand.ipynb) | Daytime cohort means and confidence intervals |
| 6 | `.\.venv\Scripts\python.exe src/prepare_dashboard_data.py` in PowerShell | Regenerated daily totals, repeat rates and store calendar in `dashboard/data/` |
| 7 | [06 Night forecast](../notebooks/06_night_demand_forecast.ipynb) | Ten historical comparisons per model and four forecast weeks |

For a separate SQL check, run [00_setup_views.sql](../sql/00_setup_views.sql) from the repository root, then run queries 01–12 in the same DuckDB connection. The setup reads both the processed files and the original orders CSV. Compare the results with the saved scorecards for [cleaning](../outputs/audit/05_validation_scorecard.csv), [economics](../outputs/unit_economics/07_m2_validation_scorecard.csv), [business questions](../outputs/business_questions/02_validation_scorecard.csv) and [the experiment](../outputs/experiment/11_m4_validation_scorecard.csv).
