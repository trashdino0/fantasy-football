"""Trade analyzer using ROS/VOR with positional need weighting."""

import pandas as pd


def _lookup(df: pd.DataFrame, names: list[str]) -> pd.DataFrame:
    return df[df["name"].isin(names)].copy()  # type: ignore[call-overload]


def evaluate_trade(
    universe: pd.DataFrame,
    give_names: list[str],
    get_names: list[str],
    need_boost: dict[str, float] | None = None,
) -> dict:
    """need_boost e.g. {'RB': 1.15} means you need RBs, incoming RBs worth 15% more."""
    need_boost = need_boost or {}
    uni = universe.set_index("name")

    def side_value(names):
        total, rows = 0.0, []
        for n in names:
            if n not in uni.index:
                rows.append({"name": n, "proj": 0, "vor": 0, "adj": 0})
                continue
            r = uni.loc[n]
            base = float(r.get("vor", r.get("proj", 0)))
            mult = float(need_boost.get(r.get("position", ""), 1.0))
            adj = base * mult
            total += adj
            rows.append(
                {
                    "name": n,
                    "position": r.get("position"),
                    "proj": float(r.get("proj", 0)),
                    "vor": float(base),
                    "adj": round(adj, 2),
                }
            )
        return total, rows

    give_val, give_rows = side_value(give_names)
    get_val, get_rows = side_value(get_names)
    delta = get_val - give_val
    if delta > 3:
        verdict = "WIN - accept"
    elif delta > 0.5:
        verdict = "Slight win"
    elif delta > -1.5:
        verdict = "Fair"
    elif delta > -4:
        verdict = "Slight loss"
    else:
        verdict = "LOSE - reject"
    return {
        "give_value": round(give_val, 2),
        "get_value": round(get_val, 2),
        "delta": round(delta, 2),
        "verdict": verdict,
        "give_rows": give_rows,
        "get_rows": get_rows,
    }
