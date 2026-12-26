"""
Zippto Night Owl
M5 Dashboard Data Preparation

Build the local analytical dataset used by Streamlit.
"""

from pathlib import Path
import json

import numpy as np
import pandas as pd


# --------------------------------------------------
# Project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

PROCESSED_DIR = PROJECT_ROOT / "outputs" / "processed"

OUTPUT_DIR = PROCESSED_DIR / "dashboard"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# Load verified analytical datasets
# --------------------------------------------------

orders = pd.read_parquet(
    PROCESSED_DIR / "orders_clean.parquet"
)

experiment = pd.read_parquet(
    PROCESSED_DIR / "experiment_assignment.parquet"
)

rider_costs = pd.read_parquet(
    PROCESSED_DIR / "rider_cost_by_hour.parquet"
)

store_nights = pd.read_parquet(
    PROCESSED_DIR / "store_night_calendar.parquet"
)

with open(
    PROJECT_ROOT / "Dataset" / "cost_sheet.json",
    encoding="utf-8"
) as file:

    cost_sheet = json.load(file)


# --------------------------------------------------
# Financial assumptions
# --------------------------------------------------

GROSS_MARGIN = cost_sheet["gross_margin_on_goods"]

PACKAGING_COST = cost_sheet["packaging_cost_per_order"]


# --------------------------------------------------
# Restrict to post-launch delivered orders
# --------------------------------------------------

dashboard_data = orders.loc[
    orders["is_post_launch"]
].copy()

assert len(dashboard_data) == 173726
assert dashboard_data["order_id"].is_unique


# --------------------------------------------------
# Attach experiment assignments
# --------------------------------------------------

dashboard_data = dashboard_data.merge(
    experiment[
        ["customer_id", "experiment_group"]
    ],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

assert dashboard_data["experiment_group"].notna().all()


# --------------------------------------------------
# Attach rider costs
# --------------------------------------------------

dashboard_data = dashboard_data.merge(
    rider_costs[
        ["hour", "rider_cost_per_order"]
    ],
    left_on="order_hour",
    right_on="hour",
    how="left",
    validate="many_to_one"
)

assert dashboard_data["rider_cost_per_order"].notna().all()


# --------------------------------------------------
# Financial calculations
# --------------------------------------------------

dashboard_data["goods_margin"] = (
    (
        dashboard_data["gmv_paise"]
        - dashboard_data["discount_paise"]
    ) / 100
) * GROSS_MARGIN

dashboard_data["net_revenue"] = (
    dashboard_data["goods_margin"]
    + dashboard_data["delivery_fee"]
)

dashboard_data["packaging_cost"] = PACKAGING_COST

dashboard_data["variable_cost"] = (
    dashboard_data["rider_cost_per_order"]
    + dashboard_data["packaging_cost"]
)

dashboard_data["cm_before_fixed"] = (
    dashboard_data["net_revenue"]
    - dashboard_data["variable_cost"]
)


# --------------------------------------------------
# Dashboard dimensions
# --------------------------------------------------

dashboard_data["experiment_week"] = (
    dashboard_data["week_number"] - 8
).astype(int)

dashboard_data["order_date"] = pd.to_datetime(
    dashboard_data["order_date"]
).astype("datetime64[ms]")

dashboard_data["hour_band"] = np.where(
    dashboard_data["is_night"],
    "Night",
    "Day"
)


# --------------------------------------------------
# Replace original customer IDs with local surrogate keys
# --------------------------------------------------

assert dashboard_data["customer_id"].notna().all()

dashboard_data["customer_key"] = pd.factorize(
    dashboard_data["customer_id"],
    sort=True
)[0] + 1

assert (
    dashboard_data["customer_key"].nunique()
    == dashboard_data["customer_id"].nunique()
)


# --------------------------------------------------
# Select dashboard fields
# --------------------------------------------------

dashboard_columns = [
    "customer_key",
    "city_clean",
    "store_id",
    "order_date",
    "experiment_week",
    "order_hour",
    "hour_band",
    "experiment_group",
    "gmv",
    "discount",
    "delivery_fee",
    "is_on_time",
    "goods_margin",
    "net_revenue",
    "rider_cost_per_order",
    "packaging_cost",
    "variable_cost",
    "cm_before_fixed"
]

dashboard_orders = dashboard_data[
    dashboard_columns
].copy()


# --------------------------------------------------
# Prepare independent fixed-cost calendar
# --------------------------------------------------

dashboard_calendar = store_nights[
    [
        "store_id",
        "city_clean",
        "order_date",
        "night_orders",
        "night_store_cost",
        "zero_order_night"
    ]
].copy()

dashboard_calendar["order_date"] = pd.to_datetime(
    dashboard_calendar["order_date"]
).astype("datetime64[ms]")

launch_date = pd.Timestamp("2026-09-28")

dashboard_calendar["experiment_week"] = (
    (
        dashboard_calendar["order_date"]
        - launch_date
    ).dt.days // 7
) + 1


# --------------------------------------------------
# Validate population
# --------------------------------------------------

assert len(dashboard_orders) == 173726

assert dashboard_orders["city_clean"].nunique() == 4

assert set(dashboard_orders["experiment_week"]) == set(
    range(1, 9)
)

assert set(dashboard_orders["hour_band"]) == {
    "Day",
    "Night"
}

assert set(dashboard_orders["experiment_group"]) == {
    "control",
    "free_delivery"
}

assert not dashboard_orders.isna().any().any()

assert "customer_id" not in dashboard_orders.columns

assert not dashboard_calendar.duplicated(
    ["store_id", "order_date"]
).any()


# --------------------------------------------------
# Reconcile verified night metrics
# --------------------------------------------------

night = dashboard_orders.loc[
    dashboard_orders["hour_band"] == "Night"
]

day = dashboard_orders.loc[
    dashboard_orders["hour_band"] == "Day"
]

night_customer_counts = (
    night.groupby("customer_key").size()
)

night_repeat_rate = (
    night_customer_counts.ge(2).mean() * 100
)

night_on_time = night["is_on_time"].mean() * 100

night_fixed_cost = (
    dashboard_calendar["night_store_cost"].sum()
)

night_total_cm = (
    night["cm_before_fixed"].sum()
    - night_fixed_cost
)

night_cm_per_order = night_total_cm / len(night)

day_cm_per_order = day["cm_before_fixed"].mean()


# --------------------------------------------------
# Independent reconciliation assertions
# --------------------------------------------------

assert len(night) == 29343
assert len(day) == 144383

assert round(night["gmv"].mean(), 2) == 475.08
assert round(day["gmv"].mean(), 2) == 575.30

assert round(night_repeat_rate, 2) == 85.72
assert round(night_on_time, 2) == 80.31

assert round(night_cm_per_order, 2) == -21.52
assert round(day_cm_per_order, 2) == 97.17

assert np.isclose(
    night_fixed_cost,
    2060800,
    atol=0.01,
    rtol=0
)

assert np.isclose(
    night_total_cm,
    -631513.43,
    atol=0.01,
    rtol=0
)


# --------------------------------------------------
# Export local dashboard datasets
# --------------------------------------------------

orders_path = OUTPUT_DIR / "dashboard_orders.parquet"

calendar_path = OUTPUT_DIR / "dashboard_store_nights.parquet"

dashboard_orders.to_parquet(
    orders_path,
    index=False,
    compression="snappy"
)

dashboard_calendar.to_parquet(
    calendar_path,
    index=False,
    compression="snappy"
)


# --------------------------------------------------
# Round-trip verification
# --------------------------------------------------

pd.testing.assert_frame_equal(
    dashboard_orders.reset_index(drop=True),
    pd.read_parquet(orders_path)
)

pd.testing.assert_frame_equal(
    dashboard_calendar.reset_index(drop=True),
    pd.read_parquet(calendar_path)
)


# --------------------------------------------------
# Verification summary
# --------------------------------------------------

print("=" * 60)
print("ZIPPTO NIGHT OWL - DASHBOARD DATA VALIDATION")
print("=" * 60)

print(f"Total orders          : {len(dashboard_orders):,}")
print(f"Night orders          : {len(night):,}")
print(f"Day orders            : {len(day):,}")
print(f"Cities                : {dashboard_orders['city_clean'].nunique()}")
print(f"Stores                : {dashboard_orders['store_id'].nunique()}")
print(f"Experiment weeks      : {dashboard_orders['experiment_week'].nunique()}")
print(f"Store nights          : {len(dashboard_calendar):,}")
print(f"Night AOV             : {night['gmv'].mean():,.2f}")
print(f"Night repeat rate     : {night_repeat_rate:.2f}%")
print(f"Night on-time rate    : {night_on_time:.2f}%")
print(f"Night CM per order    : {night_cm_per_order:.2f}")
print(f"Day CM per order      : {day_cm_per_order:.2f}")
print(f"Night fixed cost      : {night_fixed_cost:,.2f}")
print(f"Night contribution    : {night_total_cm:,.2f}")

print("=" * 60)

print("PASS: Dashboard analytical dataset validated.")
print("PASS: Financial reconciliation completed.")
print("PASS: Both Parquet exports verified.")

print(f"\nOutput directory: {OUTPUT_DIR}")

# Public dashboard inputs. Repeat rates require distinct customers at each
# filter scope, so compute them locally before dropping customer keys.
from itertools import combinations

public = PROJECT_ROOT / "dashboard" / "data"
public.mkdir(parents=True, exist_ok=True)
dims = ["city_clean", "store_id", "hour_band", "experiment_week", "experiment_group"]
daily = dashboard_orders.groupby(dims + ["order_date"], as_index=False).agg(
    order_count=("gmv", "size"), gmv=("gmv", "sum"),
    cm_before_fixed=("cm_before_fixed", "sum"), on_time=("is_on_time", "sum")
)
assert daily.order_count.sum() == len(dashboard_orders)
assert dashboard_orders.groupby("store_id").city_clean.nunique().max() == 1

scopes = []
defaults = dict(city_clean="All Cities", store_id="All stores", hour_band="All hours",
                experiment_week=0, experiment_group="All groups")
for size in range(4):
    for filters in combinations(dims[2:], size):
        for geography in ([], ["city_clean"], ["store_id"]):
            keys = geography + list(filters)
            counts = dashboard_orders.groupby(keys + ["customer_key"]).size()
            if keys:
                rates = counts.ge(2).groupby(level=list(range(len(keys)))).mean().reset_index(name="repeat_rate")
            else:
                rates = pd.DataFrame({"repeat_rate": [counts.ge(2).mean()]})
            for field in set(dims) - set(keys):
                rates[field] = defaults[field]
            scopes.append(rates)
rates = pd.concat(scopes, ignore_index=True)[dims + ["repeat_rate"]]
assert not rates.duplicated(dims).any()
for name, frame in {
    "daily": daily, "repeat_rates": rates,
    "calendar": dashboard_calendar[["city_clean", "store_id", "experiment_week", "order_date", "night_store_cost"]]
}.items():
    assert not {"customer_key", "customer_id", "order_id"}.intersection(frame.columns)
    path = public / f"{name}.parquet"
    frame.to_parquet(path, index=False)
    pd.testing.assert_frame_equal(frame.reset_index(drop=True), pd.read_parquet(path))
    print(name, len(frame))
