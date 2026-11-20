"""Waiver wire ranking."""

import pandas as pd


def score_pickups(fa: pd.DataFrame, my_roster: pd.DataFrame) -> pd.DataFrame:
    fa = fa.copy()
    if fa.empty:
        return fa
    # worst starter value per position from my roster
    worst = {}
    for pos in ["QB", "RB", "WR", "TE", "K", "DEF"]:
        vals = my_roster.loc[my_roster["position"] == pos, "proj"]
        worst[pos] = vals.min() if len(vals) else 8.0
    fa["upgrade"] = fa.apply(
        lambda r: r["proj"] - worst.get(r["position"], 8.0), axis=1
    )
    trend = pd.to_numeric(fa.get("trend", 0), errors="coerce").fillna(0)
    fa["waiver_score"] = fa["upgrade"] * 2 + trend + fa["proj"] * 0.1
    # FAAB suggestion $0-30 scaled
    mx = fa["waiver_score"].max()
    mn = fa["waiver_score"].min()
    span = (mx - mn) or 1
    fa["faab_$"] = (((fa["waiver_score"] - mn) / span) * 25 + 1).round(0).clip(1, 30)
    return fa.sort_values("waiver_score", ascending=False).reset_index(drop=True)


def drop_candidates(my_roster: pd.DataFrame, n: int = 3) -> pd.DataFrame:
    return my_roster.sort_values("proj").head(n).reset_index(drop=True)
