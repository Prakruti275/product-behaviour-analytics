"""Real buyer segmentation and simulated engagement prediction."""
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score, classification_report, silhouette_score
from sklearn.inspection import permutation_importance
from threadpoolctl import threadpool_limits
from pathlib import Path


def history(s, end):
    x = s.groupby('uid').agg(last=('day', 'max'), frequency=('sid', 'size'), monetary=('amount', 'sum'))
    x['recency'] = (end-x.pop('last')).dt.days
    return x


def run():
    orders = pd.read_csv('data/UCI_sessions.csv', parse_dates=['day'])
    rfm = history(orders, orders.day.max())
    z = StandardScaler().fit_transform(np.log1p(rfm))
    labels = KMeans(n_clusters=4, n_init=20, random_state=17).fit_predict(z)
    rfm['cluster'] = labels
    rfm.to_csv('ml/buyer_clusters.csv')
    summary = rfm.groupby('cluster').mean().join(rfm.cluster.value_counts().rename('buyers'))
    log = ['UCI descriptive clusters', summary.to_string(
    ), f'Silhouette {silhouette_score(z,labels):.3f}']
    s = pd.read_csv('data/Simulation_sessions.csv', parse_dates=['day'])
    end = pd.Timestamp('2025-03-30')
    past = s[s.day.between(end-pd.Timedelta(days=27), end)]
    future = s[s.day.between(end+pd.Timedelta(days=1), end+pd.Timedelta(days=28))]
    x = history(past, end).join(past.groupby('uid')[['seconds', 'events']].mean())
    counts = future.groupby('uid').size().reindex(x.index, fill_value=0)
    for name, y in [('engaged', counts >= 2), ('inactive', counts == 0)]:
        train, test, a, b = train_test_split(x, y, test_size=.25, random_state=5, stratify=y)
        model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
        cv = cross_val_score(model, train, a, scoring='roc_auc',
                             cv=StratifiedKFold(5, shuffle=True, random_state=7))
        model.fit(train, a)
        prob = model.predict_proba(test)[:, 1]
        importance = permutation_importance(
            model, test, b, scoring='roc_auc', n_repeats=10, random_state=3)
        log.extend(['Simulated '+name, f'Train {len(a)} test {len(b)} prevalence {b.mean():.3f} CV ROC AUC {cv.mean():.3f} +/- {cv.std():.3f} test ROC AUC {roc_auc_score(b,prob):.3f} AP {average_precision_score(b,prob):.3f}',
                   classification_report(b, prob >= .5, zero_division=0), 'Mean ROC AUC drop after shuffling', pd.Series(importance.importances_mean, index=x.columns).sort_values(ascending=False).to_string()])
    Path('ml/results.txt').write_text('\n'.join(log))
    print('\n'.join(log))


if __name__ == '__main__':
    with threadpool_limits(limits=1):
        run()
