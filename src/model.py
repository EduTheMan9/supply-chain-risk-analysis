"""PCA + K-Means pipeline on the aggregated risk features."""

import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

# Keep the leading components that together explain this share of variance.
VARIANCE_TARGET = 0.85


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
