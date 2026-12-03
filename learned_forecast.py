"""Expanding-window link prediction with strictly earlier outcome years for fitting."""
import networkx as nx
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from analyze import OUT, graph_at, load_data
from title_forecast import title_profiles, metrics


def main():
    papers, teams, _, _ = load_data()
    gold = pd.read_csv(OUT/"new_historical_pairs.csv")
    history_x, history_y, records, coefficients, samples = [], [], [], [], []
    columns = ["log_degree_low","log_degree_high","log_papers_low","log_papers_high",
               "recent_authors","same_component","log_shared","jaccard","title_cosine"]
    for year in range(2020,2026):
        past = [p for p in papers if p["year"]<year]
        graph = graph_at(teams,[p["key"] for p in past])
        nodes = sorted(graph)
        index = {u:k for k,u in enumerate(nodes)}
        adj = nx.to_scipy_sparse_array(graph,nodelist=nodes,weight=None,dtype=np.int32,format="csr")
        i,j = np.triu_indices(len(nodes),1)
        absent = np.asarray(adj[i,j]).ravel()==0
        i,j = i[absent],j[absent]
        sims,counts,_,_ = title_profiles(past,teams,nodes)
        degree = np.asarray(adj.sum(axis=1)).ravel()
        shared = np.asarray((adj@adj)[i,j]).ravel()
        total = degree[i]+degree[j]-shared
        jac = np.divide(shared,total,out=np.zeros(len(i)),where=total>0)
        active = {u for p in past if p["year"]==year-1 for u in teams[p["key"]]}
        last = np.array([u in active for u in nodes],dtype=int)
        labels = {u:k for k,c in enumerate(nx.connected_components(graph)) for u in c}
        component = np.array([labels[u] for u in nodes])
        same = component[i]==component[j]
        features = np.column_stack([np.log1p(np.minimum(degree[i],degree[j])),
                                    np.log1p(np.maximum(degree[i],degree[j])),
                                    np.log1p(np.minimum(counts[i],counts[j])),
                                    np.log1p(np.maximum(counts[i],counts[j])),last[i]+last[j],same,
                                    np.log1p(shared),jac,sims[i,j]])
        actual = gold[gold.year==year]
        hit_codes = np.array([index[u]*len(nodes)+index[v] for u,v in zip(actual.uid1,actual.uid2)])
        hits = np.isin(i*len(nodes)+j, hit_codes)
        assert hits.sum()==len(actual)
        if year>=2023:
            training = np.concatenate(history_x)
            target = np.concatenate(history_y)
            for label,width in [("structural_logit",8),("structural_title_logit",9)]:
                model = make_pipeline(StandardScaler(), LogisticRegression(
                    class_weight="balanced",C=1.0,max_iter=1000,solver="lbfgs"))
                model.fit(training[:,:width],target)
                fit = model[-1]
                assert fit.n_iter_.max()<1000
                for name,weight in zip(columns[:width],fit.coef_[0]):
                    coefficients.append(dict(test_year=year,model=label,feature=name,
                                             standardised_coefficient=weight,n_train=len(target),
                                             train_positives=int(target.sum()),last_training_year=year-1))
                scores = model.decision_function(features[:,:width]).round(10)
                for scope,mask in [("all",slice(None)),("cross_component",~same)]:
                    records.append(metrics(year,scope,label,scores[mask],hits[mask]))
        if year<2025:
            positives = np.flatnonzero(hits)
            random = np.random.default_rng(6026+year)
            negatives = random.choice(np.flatnonzero(~hits),size=100*len(positives),replace=False)
            chosen = np.concatenate([positives,negatives])
            history_x.append(features[chosen])
            history_y.append(hits[chosen])
            for k in chosen:
                samples.append(dict(outcome_year=year,uid1=nodes[i[k]],uid2=nodes[j[k]],hit=int(hits[k])))
    pd.DataFrame(records).to_csv(OUT/"learned_link_scores.csv",index=False)
    pd.DataFrame(coefficients).to_csv(OUT/"learned_link_coefficients.csv",index=False)
    pd.DataFrame(samples).to_csv(OUT/"learned_training_pairs.csv",index=False)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
