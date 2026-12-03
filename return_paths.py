"""Track first returns and the survival of individual coauthor ties by conference year."""
from collections import defaultdict

import numpy as np
import pandas as pd

from analyze import OUT, load_data


def window_uncertainty(events, entrants):
    panel = events.loc[events.years_observed >= 3].merge(
        entrants[["uid","cluster"]], on="uid", validate="one_to_one")
    blocks = []
    for _, group in panel.groupby("cohort"):
        block = []
        for _, team in group.groupby("cluster"):
            counts = []
            for label in ("A","B"):
                lag = team.loc[team.group == label, "first_lag"]
                counts.append([len(lag), int(lag.le(2).sum()), int(lag.le(3).sum())])
            block.append(counts)
        blocks.append(np.asarray(block))
    random = np.random.default_rng(6026)
    draws = np.zeros((4000,2,3), dtype=int)
    for block in blocks:
        indices = random.integers(len(block), size=(len(draws),len(block)))
        draws += block[indices].sum(axis=1)
    assert np.all(draws[:,:,0] > 0)
    percentages = 100 * draws[:,:,1:] / draws[:,:,:1]
    gaps = percentages[:,0,:] - percentages[:,1,:]
    intervals = np.percentile(np.column_stack([gaps,gaps[:,1]-gaps[:,0]]), [2.5,97.5], axis=0)
    pd.DataFrame(dict(contrast=["two_year_gap","three_year_gap","change_in_gap"],
                      low_pp=intervals[0],high_pp=intervals[1])).to_csv(
        OUT / "return_window_intervals.csv", index=False)


def main():
    papers, teams, _, _ = load_data()
    history = defaultdict(lambda: defaultdict(list))
    for paper in papers:
        key = paper["key"]
        for author in teams[key]:
            history[author][paper["year"]].append(key)
    last_year = max(p["year"] for p in papers)
    entrants = pd.read_csv(OUT / "cohorts.csv", keep_default_na=False)
    events, ties = [], []
    for row in entrants.itertuples():
        seasons = history[row.uid]
        def peers(keys):
            return {u for k in keys for u in teams[k] if u != row.uid}
        initial = peers(seasons[row.year])
        future = sorted(y for y in seasons if y > row.year)
        first = min(future, default=None)
        first_keys = sorted(seasons[first]) if first is not None else []
        matches = [bool(initial.intersection(teams[k])) for k in first_keys]
        context = "no_observed_return"
        if matches:
            context = "all_retain" if all(matches) else "mixed" if any(matches) else "none_retain"
        assert int(first is not None and first <= row.year+2) == row.returned
        y1 = seasons.get(row.year+1, [])
        y2 = seasons.get(row.year+2, [])
        events.append(dict(uid=row.uid, cohort=row.year, group=row.group, years_observed=last_year-row.year,
                           first_lag=first-row.year if first is not None else "", first_team=context,
                           first_papers="|".join(first_keys), published_y1=int(bool(y1)),
                           published_y2=int(bool(y2))))
        for partner in sorted(peers(y1)):
            tie_type = "entry_peer" if partner in initial else "new_peer"
            ties.append(dict(uid=row.uid, partner=partner, cohort=row.year, group=row.group, tie_type=tie_type,
                             repeated=int(partner in peers(y2)), focal_published_y2=int(bool(y2)),
                             year1_papers="|".join(sorted(k for k in y1 if partner in teams[k])),
                             year2_shared="|".join(sorted(k for k in y2 if partner in teams[k]))))
    events = pd.DataFrame(events)
    events["first_lag"] = pd.to_numeric(events.first_lag).astype("Int64")
    events.to_csv(OUT / "first_returns.csv", index=False)
    window_uncertainty(events, entrants)
    risk = []
    for horizon in (2, 3):
        for group, rows in events[events.years_observed >= horizon].groupby("group"):
            for lag in range(1, horizon+1):
                earlier = int(rows.first_lag.lt(lag).sum())
                observed = int(rows.first_lag.eq(lag).sum())
                risk.append(dict(horizon=horizon, group=group, lag=lag, entrants=len(rows),
                                 at_risk=len(rows)-earlier, first_returns=observed,
                                 cumulative_returns=earlier+observed))
    pd.DataFrame(risk).to_csv(OUT / "return_timing.csv", index=False)
    ties = pd.DataFrame(ties)
    ties.to_csv(OUT / "return_ties.csv", index=False)
    paired = ties.groupby(["cohort","uid","focal_published_y2","tie_type"]).repeated.mean().unstack()
    paired.dropna().to_csv(OUT / "within_author_ties.csv")
    summary = []
    for condition, subset in [("all_year1_edges", ties), ("author_publishes_year2", ties[ties.focal_published_y2 == 1])]:
        for kind, rows in subset.groupby("tie_type"):
            summary.append(dict(population=condition,tie_type=kind,authors=rows.uid.nunique(),
                                edges=len(rows), repeated=int(rows.repeated.sum())))
    pd.DataFrame(summary).to_csv(OUT / "tie_retention.csv", index=False)


if __name__ == "__main__":
    main()
