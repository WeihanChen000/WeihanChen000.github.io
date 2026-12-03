"""Cross-check headline tables from independent definitions and frozen publication records."""
import networkx as nx
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from analyze import OUT, graph_at, load_data
from forecast_links import evaluate


def verify_broker_omissions(papers, teams):
    records = pd.read_csv(OUT / "broker_paper_omissions.csv")
    cases = pd.concat([records[records.loss > 0], records.groupby("entry_year").head(1)])
    for row in cases.drop_duplicates(["entry_year", "key"]).itertuples():
        keys = [p["key"] for p in papers if p["year"] < row.entry_year]
        initial = graph_at(teams, keys)
        original = nx.node_connected_component(initial, row.uid) - {row.uid}
        initial.remove_node(row.uid)
        branches = list(nx.connected_components(initial.subgraph(original)))
        keys.extend(p["key"] for p in papers if row.entry_year <= p["year"] < row.entry_year + 2
                    and p["key"] != row.key and row.uid not in teams[p["key"]])
        end = graph_at(teams, keys)
        end.remove_node(row.uid)
        labels = {u:i for i,c in enumerate(nx.connected_components(end)) for u in c}
        recovered = sum(len(b)*len(c) for j,b in enumerate(branches) for c in branches[:j]
                        if labels[next(iter(b))] == labels[next(iter(c))])
        assert recovered == row.after_omission and row.complete - recovered == row.loss


def verify():
    papers, teams, _, _ = load_data()
    verify_broker_omissions(papers, teams)
    dates = {p["key"]:p["year"] for p in papers}
    growth = pd.read_csv(OUT/"component_growth.csv").set_index("year")
    deletions = pd.read_csv(OUT/"component_paper_deletions.csv")
    # Directly reconstruct the biggest omission in every year from the paper list.
    for year, group in deletions.groupby("year"):
        peak = group.loc[group.loss.idxmax()]
        keys = [k for k,y in dates.items() if y<=year and k != peak.key]
        network = graph_at(teams,keys)
        network.add_nodes_from(teams[peak.key])
        assert max(map(len,nx.connected_components(network))) == peak.largest_after
        assert peak.loss+peak.largest_after == growth.loc[year,"largest"]
    assert (growth.prior_authors+growth.new_authors).equals(growth.largest)
    assert len(deletions)==sum(y>=2020 for y in dates.values())
    pairs = pd.read_csv(OUT/"cross_component_ranks.csv",keep_default_na=False)
    for r in pairs.itertuples():
        for key in r.paper_keys.split("|"):
            assert dates[key]==r.year and {r.uid1,r.uid2}.issubset(teams[key])
        for uid,keys in ((r.uid1,r.prior1),(r.uid2,r.prior2)):
            assert all(dates[key]<r.year and uid in teams[key] for key in keys.split("|"))
        assert 1 <= r.best_rank <= r.worst_rank <= r.candidates
    scores = pd.read_csv(OUT/"title_forecast_scores.csv")
    cross = scores[(scores.scope=="cross_component") & (scores.method=="title_cosine")].set_index("year")
    for year, g in pairs.groupby("year"):
        assert len(g)==cross.loc[year,"targets"]
        for k in (50,500):
            recovered = ((k-g.best_rank+1)/(g.worst_rank-g.best_rank+1)).clip(0,1).sum()
            assert np.isclose(recovered,cross.loc[year,f"expected_hits{k}"])
    for r in scores[scores.method=="constant"].itertuples():
        assert np.isclose(r.average_precision,r.targets/r.candidates)
    sampled = pd.read_csv(OUT/"learned_training_pairs.csv")
    coefficients = pd.read_csv(OUT/"learned_link_coefficients.csv")
    known_hits = pd.read_csv(OUT/"new_historical_pairs.csv")
    assert not sampled.duplicated(["outcome_year","uid1","uid2"]).any()
    for year,rows in sampled.groupby("outcome_year"):
        truth = known_hits[known_hits.year==year]
        gold = set(zip(truth.uid1, truth.uid2))
        observed = np.array([(u,v) in gold for u,v in zip(rows.uid1,rows.uid2)])
        assert np.array_equal(observed,rows.hit.astype(bool))
        assert int(observed.sum())==len(gold) and len(rows)==101*len(gold)
    for r in coefficients.itertuples():
        used = sampled[sampled.outcome_year < r.test_year]
        assert (used.outcome_year.max(),len(used),used.hit.sum()) == (
            r.last_training_year,r.n_train,r.train_positives)
    # A known tied cutoff allows a separate closed-form check of the scorer.
    prediction = np.array([3,2,2,2,1])
    truth = np.array([1,1,1,0,0], dtype=bool)
    ap,hits = evaluate(prediction,truth,k=2)
    assert np.isclose(ap,average_precision_score(truth,prediction)) and np.isclose(hits,1+2/3)
    print(f"Validated {len(deletions)} omissions, {len(pairs)} cross-component hits and six full graph reconstructions.")


if __name__=="__main__":
    verify()
