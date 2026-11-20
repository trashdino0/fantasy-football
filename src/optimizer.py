"""Lineup optimizer: PuLP ILP with greedy fallback."""

import pandas as pd
from .config import STARTER_SLOTS, FLEX_ELIGIBLE


def _greedy(roster: pd.DataFrame, slots: list[str]) -> pd.DataFrame:
    df = roster.sort_values("proj", ascending=False).copy()
    df["starting"] = False
    df["slot"] = "BEN"
    remaining = slots.copy()
    # exact-position first, then FLEX
    for idx in df.index:
        pos = df.at[idx, "position"]
        if pos in remaining:
            df.at[idx, "starting"] = True
            df.at[idx, "slot"] = pos
            remaining.remove(pos)
        elif "FLEX" in remaining and pos in FLEX_ELIGIBLE:
            df.at[idx, "starting"] = True
            df.at[idx, "slot"] = "FLEX"
            remaining.remove("FLEX")
    return df


def optimize_lineup(
    roster: pd.DataFrame, slots: list[str] | None = None
) -> pd.DataFrame:
    slots = slots or STARTER_SLOTS
    roster = roster.copy().reset_index(drop=True)
    try:
        import pulp

        prob = pulp.LpProblem("lineup", pulp.LpMaximize)
        x = {i: pulp.LpVariable(f"x_{i}", cat="Binary") for i in roster.index}
        prob += pulp.lpSum(roster.at[i, "proj"] * x[i] for i in roster.index)
        # total starters
        prob += pulp.lpSum(x[i] for i in roster.index) == min(len(slots), len(roster))
        # positional caps derived from slots
        for pos in ["QB", "RB", "WR", "TE", "K", "DEF"]:
            cap = slots.count(pos) + (
                slots.count("FLEX") if pos in FLEX_ELIGIBLE else 0
            )
            idx = roster.index[roster["position"] == pos].tolist()
            if idx:
                prob += pulp.lpSum(x[i] for i in idx) <= cap
        # exact slots that are not flex must be fillable if talent exists
        prob.solve(pulp.PULP_CBC_CMD(msg=False))
        if pulp.LpStatus[prob.status] == "Optimal":
            out = roster.copy()
            out["starting"] = [bool(x[i].value()) for i in roster.index]
            # assign slot labels greedily by proj order among starters
            out["slot"] = "BEN"
            starters = out[out["starting"]].sort_values("proj", ascending=False)
            rem = slots.copy()
            for idx in starters.index:
                pos = out.at[idx, "position"]
                if pos in rem:
                    out.at[idx, "slot"] = pos
                    rem.remove(pos)
                elif "FLEX" in rem and pos in FLEX_ELIGIBLE:
                    out.at[idx, "slot"] = "FLEX"
                    rem.remove("FLEX")
                else:
                    # overflow (shouldn't happen) -> keep highest slot
                    out.at[idx, "slot"] = pos
            return out
    except Exception:
        pass
    return _greedy(roster, slots)
