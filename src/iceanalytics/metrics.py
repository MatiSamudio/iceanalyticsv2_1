"""Shared metric utilities for segmentation and reporting."""

from __future__ import annotations

import pandas as pd


def summarize_dimension(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """
    Compute a reusable summary table for one categorical dimension.

    Notes:
    - `posts` is counted as unique `post_id` values (post/event-level volume).
    - `votes_received` is coerced to numeric so summaries stay robust if bad values appear.
    """
    safe_df = df.copy()
    safe_df["votes_received"] = pd.to_numeric(safe_df["votes_received"], errors="coerce")

    out = (
        safe_df.groupby(group_col)
        .agg(
            posts=("post_id", "nunique"),
            users=("user_id", "nunique"),
            votes_sum=("votes_received", "sum"),
            votes_mean=("votes_received", "mean"),
            votes_median=("votes_received", "median"),
            votes_p25=("votes_received", lambda s: s.quantile(0.25)),
            votes_p75=("votes_received", lambda s: s.quantile(0.75)),
        )
        .reset_index()
        .sort_values("posts", ascending=False)
    )
    return out
