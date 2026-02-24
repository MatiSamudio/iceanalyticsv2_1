from __future__ import annotations

import pandas as pd


def summarize_dimension(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """
    Metrics summary used across plan/country/category/device.
    'posts' is measured as number of unique post_id (unit: post/event).
    """
    out = (
        df.groupby(group_col)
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
