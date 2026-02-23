# IceAnalyticsV2.1 — Product Activity Data Quality + Product Decisions

This repo implements the challenge **IceAnalyticsV2.1** end-to-end:
- Explore the raw dataset and measure data quality issues
- Clean with explicit canonical dictionaries
- Quarantine invalid rows with reason codes
- Recompute unreliable derived columns
- Produce metrics, segmentation, concentration and temporal analysis
- Export clean/core, quarantine and metrics summary CSVs

## Repo structure

- `data/raw/product_activity.csv`: input dataset
- `data/processed/`:
  - `clean_product_activity.csv`
  - `quarantine_product_activity.csv`
  - `metrics_summary.csv`
- `notebooks/IceAnalyticsV2_1.ipynb`: main deliverable (run top-to-bottom)

## Setup

```bash
python -m venv .venv
# Windows:
# .venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

## Run

```bash
jupyter notebook
```

Open `notebooks/IceAnalyticsV2_1.ipynb` and run all cells.

## Notes

- All transformations are deterministic and documented inside the notebook.
- The analysis only uses the cleaned/core dataset, never the raw-derived column.


## Outputs in Git

The processed CSV exports are small and kept in the repo to make results reviewable on GitHub.
