# IceAnalyticsV2.1 — Product Activity Data Quality + Product Decisions (Challenge Prototype)

This repository is a **prototype / reference implementation** for:

**Challenge 9 — IceAnalyticsV2.1: User Data & Product Decisions**  
(Penguin Academy — The Huddle redesign)

The challenge trains participants to treat data as a system output: **measure reliability first, clean with traceability, then decide with evidence**.

## Dataset disclaimer
- The dataset is **synthetic / fictional**.
- It includes **intentional inconsistencies** (duplicates, typos/variants, timestamp logic issues, unreliable derived fields).
- It contains **no real user data**.

Full context: see `docs/PROJECT_CONTEXT.md`.

## What this project demonstrates
- Exploration that quantifies issues before cleaning.
- Canonical normalization via explicit dictionaries:
  - `plan_type ∈ {free, pro, enterprise}`
  - `device_type ∈ {web, mobile, desktop}`
  - `post_category ∈ {tech, life, sports, science, finance, gaming, music, health, education, travel}`
- Quarantine of hard-invalid rows with `reason_code`.
- Recomputed `days_since_signup` from timestamps (source-of-truth), keeping raw values only for comparison.
- Metrics + plots for volume vs engagement.
- Segmentation, concentration (power users), and basic temporal trends.
- Product decisions backed by tables/plots + explicit dataset limitations.
- Deterministic exports for review.

## Repository structure
- `data/raw/product_activity.csv` — untouched RAW dataset
- `data/processed/clean_product_activity.csv` — CORE dataset used for analysis
- `data/processed/quarantine_product_activity.csv` — excluded rows + reason codes
- `data/processed/metrics_summary.csv` — aggregated metrics table
- `src/iceanalytics/cleaning.py` — cleaning + quarantine logic
- `src/iceanalytics/metrics.py` — shared metric aggregations
- `notebooks/IceAnalyticsV2_1.ipynb` — single deliverable notebook

## Environment Setup

```bash
python -m venv .venv
# Windows:
# .venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
```

## How To Run

```bash
jupyter notebook
```

Then open `notebooks/IceAnalyticsV2_1.ipynb` and run all cells from top to bottom.

## Data Quality Rules Applied

Rows are quarantined when one or more of these conditions is true:

- Unparseable `created_at` or `post_created_at`.
- Unmapped `plan_type`, `device_type`, or `post_category`.
- Logical inconsistency where `post_created_at < created_at`.

The cleaning pipeline also removes exact duplicates and recomputes `days_since_signup` from timestamps.

## Reproducibility Notes

- Cleaning and metric logic is deterministic.
- The analysis uses the clean CORE dataset only.
- Processed CSV outputs are versioned in Git for easy review and validation.
