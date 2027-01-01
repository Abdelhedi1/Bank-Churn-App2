"""SMOTE must only ever see training folds, never the data a fold is validated on."""
import numpy as np
from imblearn.over_sampling import SMOTE
from sklearn.linear_model import LogisticRegression

from app import ml


def _data(n=500, seed=1):
    rng = np.random.default_rng(seed)
    X = rng.normal(size=(n, 4))
    y = (X[:, 0] + rng.normal(scale=1.5, size=n) > 1.2).astype(int)  # about 20% positives
    return X, y


def test_smote_is_fitted_inside_each_training_fold_only(monkeypatch):
    seen = []

    class Spy(SMOTE):
        def fit_resample(self, X, y, **kw):
            seen.append(len(X))
            return super().fit_resample(X, y, **kw)

    monkeypatch.setattr(ml, "SMOTE", Spy)
    monkeypatch.setattr(ml, "N_JOBS", 1)  # keep everything in this process so the spy sees every call
    X, y = _data()
    ml._fit_grid(LogisticRegression(max_iter=500), {"C": [0.1, 1]}, X, y, True, 0)
    n_train_fold = int(len(X) * 0.8)
    folds = seen[:-1]  # last call is the final refit on all rows
    assert len(folds) == 2 * 5  # 2 settings x 5 folds
    assert all(abs(size - n_train_fold) <= 1 for size in folds), seen  # 80% of the rows, never all of them
    assert seen[-1] == len(X)


def test_returns_a_plain_model_with_unprefixed_parameters():
    X, y = _data()
    model, params = ml._fit_grid(LogisticRegression(max_iter=500), {"C": [0.1, 1]}, X, y, True, 0)
    assert isinstance(model, LogisticRegression) and set(params) == {"C"}
    assert model.predict_proba(X).shape == (len(X), 2)


def test_without_smote_nothing_is_resampled(monkeypatch):
    called = []
    monkeypatch.setattr(ml, "SMOTE", lambda **kw: called.append(1))
    X, y = _data()
    model, params = ml._fit_grid(LogisticRegression(max_iter=500), {"C": [1]}, X, y, False, 0)
    assert not called and params == {"C": 1}
