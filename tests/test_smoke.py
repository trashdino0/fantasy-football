from src.sample_data import sample_players, sample_my_roster
from src.projections import ensure_projection_column
from src.value import compute_vor, auction_values
from src.optimizer import optimize_lineup
from src.waivers import score_pickups
from src.trades import evaluate_trade


def test_full_pipeline():
    uni = ensure_projection_column(sample_players())
    assert len(uni) > 20
    valued = auction_values(compute_vor(uni, 12))
    assert "vor" in valued.columns and "auction_$" in valued.columns
    my = sample_my_roster()
    opt = optimize_lineup(my)
    assert opt["starting"].sum() >= 8
    fa = uni[~uni["name"].isin(my["name"].tolist())]
    ranked = score_pickups(fa, my)
    assert "waiver_score" in ranked.columns
    res = evaluate_trade(valued, [valued.iloc[0]["name"]], [valued.iloc[5]["name"]])
    assert "verdict" in res
