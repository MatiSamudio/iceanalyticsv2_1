"""Data cleaning pipeline for the product activity challenge dataset."""

from __future__ import annotations

from collections.abc import Mapping

import pandas as pd

# Canonical value sets used by the explicit normalization dictionaries.
PLAN_CANON = {"free", "pro", "enterprise"}
DEVICE_CANON = {"web", "mobile", "desktop"}
CATEGORY_CANON = {
    "tech",
    "life",
    "sports",
    "science",
    "finance",
    "gaming",
    "music",
    "health",
    "education",
    "travel",
}

# Explicit dictionaries make category normalization deterministic and auditable.
PLAN_MAP = {
    "free": "free",
    "pro": "pro",
    "enterprise": "enterprise",
}

DEVICE_MAP = {
    "web": "web",
    "mobile": "mobile",
    "desktop": "desktop",
}

CATEGORY_MAP = {
    # Canonical values.
    "tech": "tech",
    "life": "life",
    "sports": "sports",
    "science": "science",
    "finance": "finance",
    "gaming": "gaming",
    "music": "music",
    "health": "health",
    "education": "education",
    "travel": "travel",
    # Common variants and typos observed in this dataset.
    "sport": "sports",
    "sporst": "sports",
    "sciense": "science",
    "finanse": "finance",
    "gamming": "gaming",
    "musc": "music",
    "healt": "health",
    "educatoin": "education",
    "tehc": "tech",
    "trvael": "travel",
    "lfe": "life",
}

REQUIRED_COLUMNS = {
    "user_id",
    "created_at",
    "country",
    "plan_type",
    "user_age",
    "post_id",
    "post_category",
    "post_created_at",
    "votes_received",
    "user_total_posts",
    "days_since_signup",
    "device_type",
}


def normalize_str_series(s: pd.Series) -> pd.Series:
    """Normalize textual categorical values to a lowercase, stripped representation."""
    return s.astype("string").str.strip().str.lower()


def map_with_dict(s: pd.Series, mapping: Mapping[str, str]) -> pd.Series:
    """Map normalized values to canonical values using an explicit dictionary."""
    return s.map(mapping)


def validate_input_schema(raw: pd.DataFrame) -> None:
    """Fail fast when required columns are missing from the raw input dataframe."""
    missing = sorted(REQUIRED_COLUMNS.difference(raw.columns))
    if missing:
        missing_cols = ", ".join(missing)
        raise ValueError(f"Input dataframe is missing required columns: {missing_cols}")


def build_reason_codes(df: pd.DataFrame) -> pd.Series:
    """Build a pipe-delimited `reason_code` string for each row."""
    # Keep per-row reason buckets and populate them with positional indexing.
    reason_lists: list[list[str]] = [[] for _ in range(len(df))]

    def add_reason(mask: pd.Series, code: str) -> None:
        # Use row positions instead of index labels so this works on any dataframe index.
        for pos, flagged in enumerate(mask.fillna(False).to_numpy()):
            if flagged:
                reason_lists[pos].append(code)

    add_reason(df["created_at_dt"].isna() | df["post_created_at_dt"].isna(), "timestamp_unparseable")
    add_reason(df["plan_type_clean"].isna(), "plan_type_unmapped")
    add_reason(df["device_type_clean"].isna(), "device_type_unmapped")
    add_reason(df["post_category_clean"].isna(), "post_category_unmapped")
    add_reason(df["post_created_at_dt"] < df["created_at_dt"], "post_before_signup")

    return pd.Series(["|".join(x) for x in reason_lists], index=df.index, dtype="string")


def clean_product_activity(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, int]]:
    """
    Clean product activity data and split it into analysis-safe and quarantined rows.

    Returns:
      - core_df: canonical dataset used for downstream analysis
      - quarantine_df: excluded rows with explicit reason codes
      - stats: counts useful for QA reporting
    """
    validate_input_schema(raw)
    stats: dict[str, int] = {}

    df = raw.copy()

    # 1) Remove exact duplicates first so quality rates are not inflated.
    stats["raw_rows"] = len(df)
    stats["exact_duplicates"] = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)
    stats["rows_after_dedup"] = len(df)

    # 2) Normalize and map categorical columns to canonical values.
    df["plan_type_norm"] = normalize_str_series(df["plan_type"])
    df["device_type_norm"] = normalize_str_series(df["device_type"])
    df["post_category_norm"] = normalize_str_series(df["post_category"])

    df["plan_type_clean"] = map_with_dict(df["plan_type_norm"], PLAN_MAP)
    df["device_type_clean"] = map_with_dict(df["device_type_norm"], DEVICE_MAP)
    df["post_category_clean"] = map_with_dict(df["post_category_norm"], CATEGORY_MAP)

    # 3) Parse timestamps to UTC so temporal arithmetic is consistent.
    df["created_at_dt"] = pd.to_datetime(df["created_at"], errors="coerce", utc=True)
    df["post_created_at_dt"] = pd.to_datetime(df["post_created_at"], errors="coerce", utc=True)

    # 4) Recompute days_since_signup from timestamps and clamp impossible negatives.
    df["days_since_signup_calc"] = (df["post_created_at_dt"] - df["created_at_dt"]).dt.days.clip(lower=0)

    # Keep the original raw-derived value and compare it against the recomputed value.
    df["days_since_signup_raw"] = pd.to_numeric(df["days_since_signup"], errors="coerce")
    df["days_mismatch"] = df["days_since_signup_raw"].ne(df["days_since_signup_calc"])
    stats["days_mismatch_rows_after_dedup"] = int(df["days_mismatch"].sum())

    # 5) Build quarantine reason codes and split the dataset.
    df["reason_code"] = build_reason_codes(df)
    quarantine_df = df[df["reason_code"].ne("")].copy()
    core_df = df[df["reason_code"].eq("")].copy()

    stats["quarantine_rows"] = len(quarantine_df)
    stats["core_rows"] = len(core_df)

    # 6) Finalize core output with canonical labels and recomputed day offsets.
    core_df["plan_type"] = core_df["plan_type_clean"]
    core_df["device_type"] = core_df["device_type_clean"]
    core_df["post_category"] = core_df["post_category_clean"]
    core_df["days_since_signup"] = core_df["days_since_signup_calc"].astype("int64")

    # Keep analysis columns plus the preserved raw-derived value for transparency.
    keep_cols = [
        "user_id",
        "created_at",
        "country",
        "plan_type",
        "user_age",
        "post_id",
        "post_category",
        "post_created_at",
        "votes_received",
        "user_total_posts",
        "days_since_signup",
        "device_type",
        "days_since_signup_raw",
    ]
    core_df = core_df[keep_cols].reset_index(drop=True)

    # Preserve raw columns in quarantine for root-cause debugging.
    quarantine_keep = list(raw.columns) + ["reason_code"]
    quarantine_df = quarantine_df[quarantine_keep].reset_index(drop=True)

    return core_df, quarantine_df, stats
