"""Forecast known-author collaborations using titles available before each test year."""
from collections import defaultdict

import networkx as nx
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize

from analyze import OUT, graph_at, load_data
from forecast_links import evaluate


def title_profiles(history, teams, nodes):
    vectorizer = TfidfVectorizer(stop_words="english", min_df=2, sublinear_tf=True)
    terms = vectorizer.fit_transform(p["title"] for p in history)
    idx = {u:i for i,u in enumerate(nodes)}
    author, paper = [], []
    for j,p in enumerate(history):
        for u in teams[p["key"]]:
            author.append(idx[u])
            paper.append(j)
    bylines = csr_matrix((np.ones(len(author)),(author,paper)),shape=(len(nodes),len(history)))
    profiles = normalize(bylines @ terms)
    similarities = np.round((profiles @ profiles.T).toarray(), 10)
    return similarities, np.asarray(bylines.sum(axis=1)).ravel(), profiles, vectorizer.get_feature_names_out()


def metrics(year,scope,method,scores,hits):
    ap,h50 = evaluate(scores,hits,50)
    # Separate cutoffs are descriptive and receive uniform within-tie credit.
    _,h500 = evaluate(scores,hits,500)
    return dict(year=year,scope=scope,method=method,candidates=len(scores),targets=int(hits.sum()),
                average_precision=ap,expected_hits50=h50,expected_hits500=h500)


def main():
    papers, teams, names, _ = load_data()
    targets = pd.read_csv(OUT/"new_historical_pairs.csv")
    records, placebos, ranks = [], [], []
    for year in range(2020,2026):
        history = [p for p in papers if p["year"] < year]
        graph = graph_at(teams,[p["key"] for p in history])
        nodes = sorted(graph)
        idx = {u:i for i,u in enumerate(nodes)}
        adj = nx.to_scipy_sparse_array(graph,nodelist=nodes,weight=None,dtype=int,format="csr")
        i,j = np.triu_indices(len(nodes),1)
        absent = np.asarray(adj[i,j]).ravel() == 0
        i,j = i[absent],j[absent]
        labels = {u:k for k,c in enumerate(nx.connected_components(graph)) for u in c}
        component = np.array([labels[u] for u in nodes])
        cross = component[i]!=component[j]
        degree = np.asarray(adj.sum(axis=1)).ravel()
        shared = np.asarray((adj@adj)[i,j]).ravel()
        union = degree[i]+degree[j]-shared
        jaccard = np.divide(shared,union,out=np.zeros(len(i)),where=union>0)
        sim, counts, profiles, vocab = title_profiles(history,teams,nodes)
        scores = sim[i,j]
        gold = targets[targets.year == year]
        codes = i*len(nodes)+j
        gold_codes = np.array([idx[u]*len(nodes)+idx[v] for u,v in zip(gold.uid1,gold.uid2)])
        positions = np.searchsorted(codes,gold_codes)
        assert np.array_equal(codes[positions],gold_codes)
        hits = np.zeros(len(i),dtype=bool)
        hits[positions] = True
        assert hits.sum()==len(gold) and hits[cross].sum()==int((gold.same_component==0).sum())
        for scope, keep in [("all",slice(None)),("cross_component",cross)]:
            for method,pred in [("constant",np.zeros(len(i))),("jaccard",jaccard),
                                ("title_cosine",scores),("equal_mix",(scores+jaccard)/2)]:
                records.append(metrics(year,scope,method,pred[keep],hits[keep]))
        # Compare real title profiles with randomly reallocated profiles of similar productivity.
        a,b = i[cross],j[cross]
        cross_hits = hits[cross]
        buckets = [np.flatnonzero(np.minimum(counts,3) == n) for n in (1,2,3)]
        for rep in range(39):
            random = np.random.default_rng(year*1000+rep)
            order = np.arange(len(nodes))
            for bucket in buckets:
                order[bucket] = random.permutation(bucket)
            ap,h50 = evaluate(sim[order[a],order[b]],cross_hits)
            placebos.append(dict(year=year,rep=rep,average_precision=ap,expected_hits50=h50))
        ranked = np.sort(scores[cross])
        past_keys = defaultdict(list)
        for p in history:
            for u in teams[p["key"]]:
                past_keys[u].append(p["key"])
        for row,pos in zip(gold.itertuples(),positions):
            if not cross[pos]:
                continue
            score = scores[pos]
            left,right = np.searchsorted(ranked,score,"left"),np.searchsorted(ranked,score,"right")
            product = profiles[i[pos]].multiply(profiles[j[pos]]).tocoo()
            top = sorted(zip(product.data,product.col),key=lambda x:(-x[0],vocab[x[1]]))[:4]
            ranks.append(dict(year=year,uid1=row.uid1,uid2=row.uid2,author1=names[row.uid1],
                              author2=names[row.uid2],cosine=score,best_rank=len(ranked)-right+1,
                              worst_rank=len(ranked)-left,candidates=len(ranked),
                              shared_terms="|".join(vocab[k] for _,k in top),paper_keys=row.paper_keys,
                              prior1="|".join(sorted(past_keys[row.uid1])),prior2="|".join(sorted(past_keys[row.uid2]))))
    pd.DataFrame(records).to_csv(OUT/"title_forecast_scores.csv",index=False)
    pd.DataFrame(placebos).to_csv(OUT/"title_placebos.csv",index=False)
    pd.DataFrame(ranks).to_csv(OUT/"cross_component_ranks.csv",index=False)


if __name__ == "__main__":
    main()
