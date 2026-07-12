"""PCA + K-Means pipeline on the aggregated risk features."""

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

# Keep the leading components that together explain this share of variance.
VARIANCE_TARGET = 0.85

# Business names for the final clusterings (routes k=7, suppliers k=5, both
# with random_state=42 — the labels below are tied to that exact fit).
ROUTE_K = 7
SUPPLIER_K = 5

ROUTE_CLUSTER_NAMES = {
    0: "Chronic & volatile (Second Class)",
    1: "Reliable workhorse (Standard)",
    2: "Systematic over-promise (First Class)",
    3: "Dependable niche",
    4: "Coin-flip express (Same Day)",
    5: "High-volume backbone (Standard)",
    6: "Cancellation hotspot (Same Day)",
}
ROUTE_HIGH_RISK = [0, 2, 6]

SUPPLIER_CLUSTER_NAMES = {
    0: "Low-ticket, steadier",
    1: "Core volume backbone",
    2: "Mainstream mid-risk",
    3: "Premium erratic niche",
    4: "Ultra-high-ticket outlier",
}
SUPPLIER_HIGH_RISK = [3]


def fit_pca(features: pd.DataFrame) -> tuple[PCA, pd.DataFrame, pd.DataFrame]:
    """Standardize `features`, fit a full PCA, and return
    (fitted pca, scores, loadings) with scores/loadings cut to the components
    covering VARIANCE_TARGET of the variance.
    """
    X = StandardScaler().fit_transform(features)
    pca = PCA().fit(X)
    n_keep = int((pca.explained_variance_ratio_.cumsum() < VARIANCE_TARGET).sum()) + 1
    cols = [f"PC{i + 1}" for i in range(pca.n_components_)]
    scores = pd.DataFrame(pca.transform(X), index=features.index, columns=cols)
    loadings = pd.DataFrame(pca.components_.T, index=features.columns, columns=cols)
    return pca, scores.iloc[:, :n_keep], loadings.iloc[:, :n_keep]


def scan_kmeans(scores: pd.DataFrame, k_values: range) -> pd.DataFrame:
    """Fit K-Means for each k and return inertia + silhouette score per k."""
    rows = []
    for k in k_values:
        km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(scores)
        rows.append({"k": k, "inertia": km.inertia_,
                     "silhouette": silhouette_score(scores, km.labels_)})
    return pd.DataFrame(rows).set_index("k")


def fit_kmeans(scores: pd.DataFrame, k: int) -> pd.Series:
    """Final K-Means fit; returns cluster labels aligned to the scores index."""
    km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(scores)
    return pd.Series(km.labels_, index=scores.index, name="cluster")
