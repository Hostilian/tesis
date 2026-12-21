"""T49 step 2: can satellite pixels predict soil metals at Trimpancho (Iberian Pyrite Belt)?

Fixed rule (written before any score was seen):
  targets   log10 Fe %, Cu, Pb, Zn, As ppm (pXRF means, Zenodo 23120884)
  features  A) Sentinel-2 summer-2025 median, 10 bands + 6 indices (t49_extract.py)
            B) the same samples' LAB spectra (ASD 350-2500 nm) resampled to the
               10 S2 bands + same indices: an upper bound for what a perfect,
               cloud-free, vegetation-free S2 pixel could ever give
  models    mean-only baseline, ridge (standardised, alpha by inner CV),
            random forest (200 trees), LightGBM (200 trees, small leaves)
  CV        1) random 5-fold, for contrast only (leaks space)
            2) spatial blocks: 250 m grid, GroupKFold 5, repeated over 5 grid offsets
            3) leave-one-strip-out: 5 west-east strips of equal width (~630 m),
               the closest thing to "hold out a whole pile / deposit" this site allows
  subsets   all samples; background soils only (n=69, the "what is underneath" case)
  extra     mine-waste vs background classification (ROC AUC) under the same CV
  p-values  999 (ridge) / 99 (RF) label permutations under spatial-block CV;
            plain permutation ignores spatial autocorrelation, so it is optimistic.
Output: T49_data/T49_scores.csv, T49_data/T49_run.json
"""
import json
import warnings
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, RidgeCV
from sklearn.metrics import r2_score, roc_auc_score
from sklearn.model_selection import GroupKFold, KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "T49_data"
SEED = 20261220
BANDS = ["blue", "green", "red", "rededge1", "rededge2", "rededge3", "nir", "nir08", "swir16", "swir22"]
# S2A centre / FWHM (nm), ESA spectral response summary
S2_SRF = {"blue": (492, 66), "green": (560, 36), "red": (665, 31), "rededge1": (704, 15),
          "rededge2": (740, 15), "rededge3": (783, 20), "nir": (833, 106), "nir08": (865, 21),
          "swir16": (1614, 91), "swir22": (2202, 175)}
TARGETS = {"Fe": "Fe_prcnt_mean", "Cu": "Cu_ppm_mean", "Pb": "Pb_ppm_mean", "Zn": "Zn_ppm_mean", "As": "As_ppm_mean"}


def indices(f):
    eps = 1e-6
    f = f.copy()
    f["ndvi"] = (f.nir - f.red) / (f.nir + f.red + eps)
    f["iron_oxide_r_b"] = f.red / (f.blue + eps)
    f["ferrous_swir_nir"] = f.swir22 / (f.nir08 + eps)
    f["ferric_nir_red"] = f.nir08 / (f.red + eps)
    f["clay_swir"] = f.swir16 / (f.swir22 + eps)
    f["bsi"] = ((f.swir16 + f.red) - (f.nir + f.blue)) / ((f.swir16 + f.red) + (f.nir + f.blue) + eps)
    return f


def lab_as_s2(samples):
    p = D / "raw" / "ASD_Fieldspec_4_hyperspectral_spectroscopy_in_Trimpancho.csv"
    s = pd.read_csv(p, sep=";", skiprows=6, decimal=",")
    s = s.loc[:, ~s.columns.str.startswith("Unnamed")]
    wl = s.iloc[:, 0].values.astype(float)
    out = {}
    for b, (c, fw) in S2_SRF.items():
        w = np.exp(-0.5 * ((wl - c) / (fw / 2.355)) ** 2)
        out[b] = (s.iloc[:, 1:].values * w[:, None]).sum(0) / w.sum()
    lab = pd.DataFrame(out, index=s.columns[1:])
    return indices(lab.reindex(samples).reset_index(drop=True))


def models():
    return {
        "ridge": lambda: make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-3, 3, 25))),
        "rf": lambda: RandomForestRegressor(n_estimators=200, min_samples_leaf=3, random_state=SEED, n_jobs=1),
        "lgbm": lambda: lgb.LGBMRegressor(n_estimators=200, learning_rate=0.05, num_leaves=7,
                                          min_child_samples=8, subsample=0.8, subsample_freq=1,
                                          colsample_bytree=0.8, random_state=SEED, verbose=-1),
    }


def splits(df, scheme, rep=0):
    n = len(df)
    if scheme == "random":
        return list(KFold(5, shuffle=True, random_state=SEED + rep).split(np.zeros(n)))
    if scheme == "block250":
        rng = np.random.default_rng(SEED + rep)
        ox, oy = rng.uniform(0, 250, 2)
        g = ((df.x_utm + ox) // 250).astype(int).astype(str) + "_" + ((df.y_utm + oy) // 250).astype(int).astype(str)
        return list(GroupKFold(5).split(np.zeros(n), groups=g))
    if scheme == "strip":
        edges = np.linspace(df.x_utm.min(), df.x_utm.max() + 1e-6, 6)
        g = np.digitize(df.x_utm, edges[1:-1])
        return [(np.where(g != k)[0], np.where(g == k)[0]) for k in range(5)]
    raise ValueError(scheme)


def cv_predict(X, y, make, folds):
    pred = np.full(len(y), np.nan)
    for tr, te in folds:
        if make is None:
            pred[te] = y[tr].mean()
        else:
            m = make()
            m.fit(X[tr], y[tr])
            pred[te] = m.predict(X[te])
    return pred


def score(y, p):
    return r2_score(y, p), spearmanr(y, p).correlation


def main():
    df = pd.read_csv(D / "s2_features.csv").dropna(subset=list(TARGETS.values())).reset_index(drop=True)
    df["Sample"] = df.Sample.str.strip()  # source file has "T028 " with a trailing space
    feats = BANDS + ["ndvi", "iron_oxide_r_b", "ferrous_swir_nir", "ferric_nir_red", "clay_swir", "bsi"]
    lab = lab_as_s2(df.Sample)
    fsets = {"S2_pixels": df[feats].values, "lab_spectra_as_S2": lab[feats].values}
    rows = []
    for subset in ["all", "background"]:
        idx = np.arange(len(df)) if subset == "all" else np.where(df.Class == "Background")[0]
        sub = df.iloc[idx].reset_index(drop=True)
        for scheme, reps in [("random", 1), ("block250", 5), ("strip", 1)]:
            fold_sets = [splits(sub, scheme, r) for r in range(reps)]
            for el, col in TARGETS.items():
                y = np.log10(sub[col].clip(lower=1).values)
                for fs, Xall in fsets.items():
                    X = Xall[idx]
                    for mname, make in [("mean_only", None)] + list(models().items()):
                        r2s, rhos = [], []
                        for folds in fold_sets:
                            p = cv_predict(X, y, make, folds)
                            r2, rho = score(y, p)
                            r2s.append(r2)
                            rhos.append(rho)
                        rows.append(dict(subset=subset, n=len(sub), cv=scheme, element=el, features=fs,
                                         model=mname, r2_mean=np.mean(r2s), r2_min=np.min(r2s),
                                         r2_max=np.max(r2s), spearman_mean=np.nanmean(rhos)))
        pd.DataFrame(rows).to_csv(D / "T49_scores.csv", index=False)
        print("done", subset, flush=True)
    sc = pd.DataFrame(rows)
    sc.to_csv(D / "T49_scores.csv", index=False)

    # classification: mine waste (any non-background class) vs background
    cls = []
    # two samples (T042, T085) have no class in the source file: left out here
    dfc = df.dropna(subset=["Class"]).reset_index(drop=True)
    keep = df.Class.notna().values
    yb = (dfc.Class != "Background").astype(int).values
    for scheme, reps in [("random", 1), ("block250", 5), ("strip", 1)]:
        for fs, Xf in fsets.items():
            X = Xf[keep]
            for mname, make in [("logit", lambda: make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))),
                                ("rf", lambda: RandomForestClassifier(n_estimators=200, min_samples_leaf=3, random_state=SEED, n_jobs=1))]:
                aucs = []
                for r in range(reps):
                    p = np.full(len(yb), np.nan)
                    for tr, te in splits(dfc, scheme, r):
                        m = make().fit(X[tr], yb[tr])
                        p[te] = m.predict_proba(X[te])[:, 1]
                    aucs.append(roc_auc_score(yb, p))
                cls.append(dict(cv=scheme, features=fs, model=mname, auc_mean=float(np.mean(aucs)),
                                auc_min=float(np.min(aucs)), auc_max=float(np.max(aucs))))
    pd.DataFrame(cls).to_csv(D / "T49_classification.csv", index=False)

    # permutation p for the S2, all-samples, block CV, ridge + RF (one grid offset)
    rng = np.random.default_rng(SEED)
    folds = splits(df, "block250", 0)
    perm = {}
    X = fsets["S2_pixels"]
    for el, col in TARGETS.items():
        y = np.log10(df[col].clip(lower=1).values)
        for mname, nperm in [("ridge", 999), ("rf", 99)]:
            if mname == "rf":
                make = lambda: RandomForestRegressor(n_estimators=150, min_samples_leaf=3, random_state=SEED, n_jobs=1)
            else:
                make = models()["ridge"]
            obs = r2_score(y, cv_predict(X, y, make, folds))
            null = np.array([r2_score(yp, cv_predict(X, yp, make, folds))
                             for yp in (rng.permutation(y) for _ in range(nperm))])
            perm[f"{el}_{mname}"] = dict(r2_obs=obs, n_perm=nperm,
                                         p=float((1 + (null >= obs).sum()) / (nperm + 1)),
                                         null_p95=float(np.quantile(null, 0.95)))
        print("perm", el, flush=True)
    run = dict(seed=SEED, n_samples=int(len(df)), class_counts=df.Class.value_counts().to_dict(),
               features=feats, permutation=perm)
    (D / "T49_run.json").write_text(json.dumps(run, indent=1, default=float))


if __name__ == "__main__":
    main()
