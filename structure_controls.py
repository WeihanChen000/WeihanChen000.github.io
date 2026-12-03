"""Compare the projected network with year-constrained random bylines and alternative partitions."""
from collections import Counter, defaultdict
from itertools import combinations
import random

import networkx as nx
import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score

from analyze import OUT, graph_at, load_data


def reassign(by_year, teams, seed, sweeps):
    rng = random.Random(seed)
    shuffled, accepted, attempts = {}, 0, 0
    for keys in by_year.values():
        rows = [list(teams[k]) for k in keys]
        members = [set(row) for row in rows]
        slots = [(p, j) for p, row in enumerate(rows) for j in range(len(row))]
        expected = Counter(u for row in rows for u in row)
        count = sweeps * len(slots)
        attempts += count
        for _ in range(count):
            p, j = rng.choice(slots)
            q, k = rng.choice(slots)
            u, v = rows[p][j], rows[q][k]
            if p == q or v in members[p] or u in members[q]:
                continue
            rows[p][j], rows[q][k] = v, u
            members[p].remove(u)
            members[p].add(v)
            members[q].remove(v)
            members[q].add(u)
            accepted += 1
        assert Counter(u for row in rows for u in row) == expected
        for key, row in zip(keys, rows):
            assert len(row) == len(set(row)) == len(teams[key])
            shuffled[key] = row
    return shuffled, accepted / attempts


def describe(graph):
    groups = nx.community.louvain_communities(graph, weight="weight", seed=6026)
    return dict(largest=len(max(nx.connected_components(graph), key=len)),
                components=nx.number_connected_components(graph),
                repeat_edges=sum(d["weight"] > 1 for _,_,d in graph.edges(data=True)),
                modularity=nx.community.modularity(graph, groups, weight="weight"))


def stability(graph, teams, keys, end_year):
    fractional = graph.copy()
    nx.set_edge_attributes(fractional, 0.0, "weight")
    for key in keys:
        for u,v in combinations(teams[key], 2):
            fractional[u][v]["weight"] += 1 / (len(teams[key])-1)
    reference = nx.community.louvain_communities(graph, weight="weight", seed=6026)
    label = {u:i for i,c in enumerate(reference) for u in c}
    largest = sorted(max(nx.connected_components(graph), key=len))
    rows = []
    for strategy, network in [("full", graph), ("fractional", fractional)]:
        for resolution in (0.5, 1, 2):
            for seed in (3, 17, 41, 89, 6026):
                partition = nx.community.louvain_communities(network, weight="weight",
                                                              resolution=resolution, seed=seed)
                new = {u:i for i,c in enumerate(partition) for u in c}
                rows.append(dict(through=end_year, weighting=strategy,resolution=resolution,seed=seed,
                                 groups=len(partition), groups_in_largest=len({new[u] for u in largest}),
                                 ari_largest=adjusted_rand_score([label[u] for u in largest],
                                                                 [new[u] for u in largest])))
    return rows


def main():
    papers, teams, _, _ = load_data()
    runs, partitions = [], []
    for end_year in (2019, 2022, 2025):
        by_year = defaultdict(list)
        for p in papers:
            if p["year"] <= end_year:
                by_year[p["year"]].append(p["key"])
        keys = [p["key"] for p in papers if p["year"] <= end_year]
        graph = graph_at(teams, keys)
        runs.append(dict(through=end_year,mode="observed",sweeps=0,run=0,accepted=0,**describe(graph)))
        partitions.extend(stability(graph,teams,keys,end_year))
        settings = [(10,39), (30,15)] if end_year == 2022 else [(10,39)]
        for sweeps, reps in settings:
            for rep in range(reps):
                seed = end_year * 100000 + sweeps * 1000 + rep
                changed, rate = reassign(by_year,teams,seed,sweeps)
                network = graph_at(changed, keys)
                runs.append(dict(through=end_year,mode="shuffled",sweeps=sweeps,run=rep,
                                 accepted=rate,**describe(network)))
    pd.DataFrame(runs).to_csv(OUT/"byline_null_runs.csv",index=False)
    pd.DataFrame(partitions).to_csv(OUT/"partition_stability.csv",index=False)


if __name__ == "__main__":
    main()
