# Project Context — IceAnalyticsV2.1 (Challenge 9 Prototype)

## What this repository is
This repository is a **prototype / reference run-through** for the internal challenge:

**Challenge 9 — IceAnalyticsV2.1: User Data & Product Decisions**  
(Penguin Academy — The Huddle redesign)

The goal is to validate that the challenge instructions are:
- clear enough for participants,
- technically feasible within the intended time window,
- evaluable with verifiable evidence (not “feelings”),
- aligned with The Huddle’s focus: systems + reliability + decisions.

## Dataset disclaimer (important)
- The dataset used here is **synthetic / fictional**.
- It contains **intentional inconsistencies** to simulate production data issues.
- It does **not** represent any real users, and must not be interpreted as real business performance.

## What participants are expected to learn
This challenge is not “advanced Data Science”. It is **structured thinking applied to messy product data**:

1) **Unit of analysis discipline**
- Each row is an event tied to a post.
- Some user attributes are repeated per row (risk of biased averages).

2) **Measure-first data quality**
- Quantify nulls, duplicates, category fragmentation, and logical timestamp issues.
- No cleaning without measurement.

3) **Controlled cleaning**
- Canonical dictionaries (plan/device/category) with explicit mappings.
- Hard-invalid rows moved to **quarantine** with reason codes.
- Derived columns re-computed from source timestamps (don’t trust provided derivatives blindly).

4) **Metrics that don’t lie**
- Separate volume (#posts) from engagement (votes).
- Compare averages carefully (event-level vs user-level) and explain bias/outliers.

5) **Decision-making with evidence**
- Segment comparisons (free vs pro, top countries/categories).
- Concentration analysis (power users dominating volume/engagement).
- Basic temporal trends.
- Product actions supported by tables/plots + stated limitations.

## Deliverables produced by the notebook
The notebook exports deterministic outputs to `data/processed/`:
- `clean_product_activity.csv` — CORE dataset used for analysis
- `quarantine_product_activity.csv` — excluded rows + `reason_code`
- `metrics_summary.csv` — aggregated metrics by plan/country/category/device

## Non-goals
- Predictive modeling
- Statistical inference beyond simple descriptive summaries
- “More charts” as a substitute for reliable data and clear definitions
