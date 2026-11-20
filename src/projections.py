"""Projections + scoring. PPR default; nflreadpy optional with cache."""

import os
import pandas as pd
from .config import SCORING


def ppr_points(
    receptions=0, rec_yds=0, rush_yds=0, pass_yds=0, tds=0, turnovers=0
) -> float:
    s = SCORING
    return (
        receptions * s["reception"]
        + rec_yds * s["rec_yard"]
        + rush_yds * s["rush_yard"]
        + pass_yds * s["pass_yard"]
        + tds * s["rush_rec_td"]
        + turnovers * s["turnover"]
    )


def blend_projection(
    avg: float, last3: float | None = None, ecr: float | None = None
) -> float:
    """Weighted blend: recent form matters most, then season avg, then ECR fallback."""
    if last3 is not None and ecr is not None:
        return 0.5 * last3 + 0.3 * avg + 0.2 * ecr
    if last3 is not None:
        return 0.6 * last3 + 0.4 * avg
    return float(avg)


def ensure_projection_column(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if "proj" not in df.columns:
        if "avg" in df.columns:
            df["proj"] = df["avg"]
        else:
            df["proj"] = 0.0
    df["proj"] = pd.to_numeric(df["proj"], errors="coerce").fillna(0)
    if "avg" not in df.columns:
        df["avg"] = df["proj"]
    return df


def load_nflverse_weekly(season: int, cache_dir="data") -> pd.DataFrame | None:
    """Lazy nflreadpy load, cached to parquet. Returns None if unavailable."""
    path = os.path.join(cache_dir, f"weekly_{season}.parquet")
    if os.path.exists(path):
        try:
            return pd.read_parquet(path)
        except Exception:
            pass
    try:
        import nflreadpy as nfl

        df = nfl.load_player_stats(seasons=[season])
        os.makedirs(cache_dir, exist_ok=True)
        try:
            df.to_parquet(path)
        except Exception:
            pass
        return df
    except Exception:
        return None
