"""Score every historical nonedge before observing the next RecSys research track."""
from collections import Counter
from itertools import combinations
from math import comb

import networkx as nx
import numpy as np
import pandas as pd

from analyze import OUT, graph_at, load_data


def evaluate(scores, hits, k=50):
    # Accumulate whole equal-score blocks for average precision. At the cutoff,
    # a uniform ordering within the tied block yields the expected hit count.
    levels, bins = np.unique(scores, return_inverse=True)
    sizes = np.bincount(bins, minlength=len(levels))[::-1]
    positives = np.bincount(bins, weights=hits, minlength=len(levels))[::-1]
    end = sizes.cumsum()
    precision = positives.cumsum() / end
    slots = np.clip(k - (end - sizes), 0, sizes)
    return float(np.dot(positives, precision) / hits.sum()), float(np.dot(slots, positives/sizes))


def main():
    papers, teams, names, _ = load_data()
    coverage, metrics, examples, exclusions = [], [], [], []
    for year in range(2020, 2026):
        graph = graph_at(teams, [p["key"] for p in papers if p["year"] < year])
        nodes = sorted(graph)
        index = {u: i for i, u in enumerate(nodes)}
        adj = nx.to_scipy_sparse_array(graph, nodelist=nodes, weight=None, dtype=np.int32, format="csr")
        edges = set()
        observed = {}
        for p in papers:
            if p["year"] == year:
                for u,v in combinations(sorted(teams[p["key"]]), 2):
                    edges.add((u,v))
                    observed.setdefault((u,v), []).append(p["key"])
        new = {(u,v) for u,v in edges if not graph.has_edge(u,v)}
        eligible = sorted((index[u],index[v]) for u,v in new if u in index and v in index)
        i,j = np.triu_indices(len(nodes), k=1)
        absent = np.asarray(adj[i,j]).ravel() == 0
        i,j = i[absent],j[absent]
        pair_code = i * len(nodes) + j
        target = np.array([a*len(nodes)+b for a,b in eligible], dtype=pair_code.dtype)
        hits = np.isin(pair_code, target)
        assert hits.sum() == len(eligible) and len(i) == comb(len(nodes),2)-graph.number_of_edges()
        cn = np.asarray((adj @ adj)[i,j]).ravel()
        degree = np.asarray(adj.sum(axis=1)).ravel()
        prior_year = Counter(u for p in papers if p["year"] == year-1 for u in teams[p["key"]])
        activity = np.array([prior_year[u] for u in nodes], dtype=int)
        possible = degree[i] + degree[j] - cn
        jaccard = np.divide(cn, possible, out=np.zeros(len(cn)), where=possible>0)
        comp = {u:k for k,group in enumerate(nx.connected_components(graph)) for u in group}
        across = 0
        lost_targets, lost_closures = Counter(), Counter()
        for a,b in eligible:
            u,v = nodes[a],nodes[b]
            shared = len(set(graph[u]).intersection(graph[v]))
            same = comp[u] == comp[v]
            across += int(not same)
            keys = observed[u,v]
            if len(keys) == 1:
                lost_targets[keys[0]] += 1
                lost_closures[keys[0]] += int(shared > 0)
            examples.append(dict(year=year, author1=names[u], author2=names[v], uid1=u, uid2=v,
                                 same_component=int(same), shared_neighbors=shared,
                                 paper_keys="|".join(sorted(observed[u,v]))))
        assert int(cn[hits].sum()) == sum(r["shared_neighbors"] for r in examples if r["year"]==year)
        for paper in (p for p in papers if p["year"] == year):
            key = paper["key"]
            exclusions.append(dict(year=year,excluded_paper=key,lost_targets=lost_targets[key],
                                   lost_closures=lost_closures[key]))
        coverage.append(dict(year=year, all_new_edges=len(new), old_old_targets=len(eligible),
                             involves_new_author=len(new)-len(eligible), candidates=len(cn),
                             has_shared_neighbor=int((cn[hits]>0).sum()), cross_component=across,
                             nonedges_with_shared_neighbor=int((cn>0).sum())))
        for method, scores in [("constant",np.zeros_like(cn)), ("common_neighbors",cn),
                               ("jaccard",jaccard), ("degree_product",degree[i]*degree[j]),
                               ("recent_activity",activity[i]*activity[j])]:
            ap, hits50 = evaluate(scores, hits)
            metrics.append(dict(year=year,method=method,average_precision=ap,
                                expected_hits_at_50=hits50, precision_at_50=hits50/50))
    pd.DataFrame(coverage).to_csv(OUT / "link_opportunities.csv", index=False)
    pd.DataFrame(metrics).to_csv(OUT / "link_scores.csv", index=False)
    pd.DataFrame(examples).to_csv(OUT / "new_historical_pairs.csv", index=False)
    pd.DataFrame(exclusions).to_csv(OUT / "link_paper_influence.csv", index=False)


if __name__ == "__main__":
    main()
