"""VOR, tiers, auction values."""

import pandas as pd
from .config import replacement_counts, AUCTION_BUDGET


def compute_vor(df: pd.DataFrame, num_teams: int = 12) -> pd.DataFrame:
    df = df.copy()
    repl_n = replacement_counts(num_teams)
    vor, tier_break = [], []
    for pos, grp in df.groupby("position"):
        g = grp.sort_values("proj", ascending=False).copy()
        n = repl_n.get(pos, max(1, len(g) // max(num_teams, 1)))
        repl_val = g.iloc[min(n - 1, len(g) - 1)]["proj"] if len(g) else 0
        g["replacement"] = repl_val
        g["vor"] = g["proj"] - repl_val
        # simple tiers: dropoff > 1.5 pts starts new tier
        tiers, cur = [], 1
        prev = None
        for _, r in g.sort_values("proj", ascending=False).iterrows():
            if prev is not None and (prev - r["proj"]) > 1.5:
                cur += 1
            tiers.append(cur)
            prev = r["proj"]
        g["tier"] = tiers
        vor.append(g)
    out = pd.concat(vor, ignore_index=True) if vor else df
    return out.sort_values("vor", ascending=False).reset_index(drop=True)


def auction_values(df: pd.DataFrame, budget: int = AUCTION_BUDGET) -> pd.DataFrame:
    df = df.copy()
    pos_vor = df[["position", "vor"]].copy()
    pos_vor["vor_pos"] = pos_vor.groupby("position")["vor"].transform(
        lambda s: (s - s.min()).clip(lower=0)
    )
    total = pos_vor["vor_pos"].sum() or 1
    df["auction_$"] = (pos_vor["vor_pos"] / total * budget).round(1)
    return df


def adp_steals(df: pd.DataFrame) -> pd.DataFrame:
    """Players where VOR rank is much better than ADP (steals) or worse (reaches)."""
    df = df.copy()
    if "adp" not in df.columns:
        return df
    df["vor_rank"] = df["vor"].rank(ascending=False, method="min")
    df["adp_diff"] = df["adp"] - df["vor_rank"]  # positive = steal
    return df.sort_values("adp_diff", ascending=False)
