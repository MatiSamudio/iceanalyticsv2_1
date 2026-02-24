from __future__ import annotations

import pandas as pd


PLAN_CANON = {"free", "pro", "enterprise"}
DEVICE_CANON = {"web", "mobile", "desktop"}
CATEGORY_CANON = {"tech", "life", "sports", "science", "finance", "gaming", "music", "health", "education", "travel"}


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
    # canonical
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
    # common variants / typos observed in this dataset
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


def normalize_str_series(s: pd.Series) -> pd.Series:
    return s.astype("string").str.strip().str.lower()


def map_with_dict(s: pd.Series, mapping: dict[str, str]) -> pd.Series:
    return s.map(mapping)


def build_reason_codes(df: pd.DataFrame) -> pd.Series:
    reasons = []

    # row-wise reasons as lists, then joined
    reason_lists = [[] for _ in range(len(df))]

    def add_reason(mask: pd.Series, code: str) -> None:
        idx = mask[mask].index
        for i in idx:
            reason_lists[i].append(code)

    add_reason(df["created_at_dt"].isna() | df["post_created_at_dt"].isna(), "timestamp_unparseable")
    add_reason(df["plan_type_clean"].isna(), "plan_type_unmapped")
    add_reason(df["device_type_clean"].isna(), "device_type_unmapped")
    add_reason(df["post_category_clean"].isna(), "post_category_unmapped")
    add_reason(df["post_created_at_dt"] < df["created_at_dt"], "post_before_signup")

    return pd.Series(["|".join(x) for x in reason_lists], index=df.index, dtype="string")


def clean_product_activity(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, int]]:
    """
    Returns:
      - core_df: clean dataset used for analysis
      - quarantine_df: excluded rows with reason_code
      - stats: counts useful for reporting (duplicates removed, mismatches, etc.)
    """
    stats: dict[str, int] = {}

    df = raw.copy()

    # 1) remove exact duplicates
    stats["raw_rows"] = len(df)
    stats["exact_duplicates"] = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)
    stats["rows_after_dedup"] = len(df)

    # 2) normalize + map categorical columns
    df["plan_type_norm"] = normalize_str_series(df["plan_type"])
    df["device_type_norm"] = normalize_str_series(df["device_type"])
    df["post_category_norm"] = normalize_str_series(df["post_category"])

    df["plan_type_clean"] = map_with_dict(df["plan_type_norm"], PLAN_MAP)
    df["device_type_clean"] = map_with_dict(df["device_type_norm"], DEVICE_MAP)
    df["post_category_clean"] = map_with_dict(df["post_category_norm"], CATEGORY_MAP)

    # 3) parse timestamps
    df["created_at_dt"] = pd.to_datetime(df["created_at"], errors="coerce", utc=False)
    df["post_created_at_dt"] = pd.to_datetime(df["post_created_at"], errors="coerce", utc=False)

    # 4) recompute days_since_signup (clamp min 0)
    df["days_since_signup_calc"] = (df["post_created_at_dt"] - df["created_at_dt"]).dt.days.clip(lower=0)

    # mismatch count is computed BEFORE we overwrite days_since_signup
    df["days_since_signup_raw"] = df["days_since_signup"]
    df["days_mismatch"] = df["days_since_signup_raw"].ne(df["days_since_signup_calc"])
    stats["days_mismatch_rows_after_dedup"] = int(df["days_mismatch"].sum())

    # 5) quarantine reason codes
    df["reason_code"] = build_reason_codes(df)

    quarantine_df = df[df["reason_code"].ne("")].copy()
    core_df = df[df["reason_code"].eq("")].copy()

    stats["quarantine_rows"] = len(quarantine_df)
    stats["core_rows"] = len(core_df)

    # 6) finalize core: enforce canonical columns
    core_df["plan_type"] = core_df["plan_type_clean"]
    core_df["device_type"] = core_df["device_type_clean"]
    core_df["post_category"] = core_df["post_category_clean"]

    core_df["days_since_signup"] = core_df["days_since_signup_calc"].astype("int64")

    # keep minimal columns + the preserved raw-derived for comparison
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

    # quarantine: keep raw columns + reason_code
    quarantine_keep = list(raw.columns) + ["reason_code"]
    quarantine_df = quarantine_df[quarantine_keep].reset_index(drop=True)

    return core_df, quarantine_df, stats
