"""Refit the research website's explorer models and write docs/model-data.js.

These are the two UNWEIGHTED logistic regressions from step 15 of OsteoporosisML.py
(temporal validation): trained on the 2005-2014 cycles, tested once on 2017-March 2020,
same 15 predictors (16 columns, no race input) and the same pipeline (median imputation
-> standard scaling -> L2 logistic regression). The script checks that it reproduces the
test AUCs in outputs/temporal_validation.csv before writing anything.

The browser applies the model on the raw scale, so the scaler is folded into the
coefficients: coef_raw = coef / scale and intercept_raw = intercept - sum(coef * mean / scale).
Missing answers are filled with the training medians, exactly as the imputer does.

Run from the repo root:  python docs/export_research_model.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import OsteoporosisML as om  # noqa: E402

FEATURES = [c for cols in om.FEATURE_GROUPS.values() for c in cols]
assert len(FEATURES) == 16 and not set(FEATURES) & om.BMD_DENYLIST

df = pd.read_csv(os.path.join(ROOT, 'data', 'processed', 'analysis_cohort_postmenopausal.csv'))
assert len(df) == 2820, len(df)
X = om.encode_features(df)[FEATURES]
test = (df['survey_cycle'] == om.TEMPORAL_TEST_CYCLE).to_numpy()

reported = pd.read_csv(os.path.join(ROOT, 'outputs', 'temporal_validation.csv'))
reported = reported[reported['Model'] == 'Logistic regression, unweighted'].set_index('Target')

out = {'version': 'temporal-logistic-all-races-v2',
       'features': FEATURES,
       'train_n': int((~test).sum()), 'test_n': int(test.sum()),
       'description': 'Unweighted L2 logistic regression; all races, no race input; '
                      'trained on 2005-2014 cycles, tested on 2017-March 2020.',
       'targets': {}}

for target, label in [('at_risk', 'Osteopenia+ (T<=-1.0)'), ('osteoporosis', 'Osteoporosis (T<=-2.5)')]:
    y = df[target].astype(int).to_numpy()
    pipe = om._pipe(LogisticRegression(max_iter=1000, random_state=om.SEED)).fit(X[~test], y[~test])
    p = pipe.predict_proba(X[test])[:, 1]
    auc = roc_auc_score(y[test], p)
    assert round(auc, 3) == reported.loc[label, 'Test AUC'], (label, auc)

    med = pipe.named_steps['imputer'].statistics_
    mean = pipe.named_steps['scaler'].mean_
    scale = pipe.named_steps['scaler'].scale_
    lr = pipe.named_steps['model']
    coef = lr.coef_[0] / scale
    icpt = lr.intercept_[0] - np.sum(lr.coef_[0] * mean / scale)

    # the browser formula must equal sklearn on every woman
    V = np.where(X.isna(), med, X.to_numpy(dtype=float))
    p_js = 1 / (1 + np.exp(-(icpt + V @ coef)))
    assert np.allclose(p_js, pipe.predict_proba(X)[:, 1], atol=1e-9)

    out['targets'][target] = {
        'intercept': float(icpt), 'coefficients': [float(c) for c in coef],
        'medians': [float(m) for m in med],
        'test_auc': float(auc), 'test_brier': float(brier_score_loss(y[test], p)),
        'test_mean_prediction': float(p.mean()), 'test_observed': float(y[test].mean()),
        'train_events': int(y[~test].sum()), 'test_events': int(y[test].sum())}
    print(f"{label}: test AUC {auc:.3f}  Brier {brier_score_loss(y[test], p):.3f}  "
          f"mean predicted {p.mean():.3f} vs observed {y[test].mean():.3f}")

with open(os.path.join(HERE, 'model-data.js'), 'w', encoding='utf-8') as f:
    f.write('const RESEARCH_MODEL = ' + json.dumps(out, indent=2) + ';\n')
print('wrote docs/model-data.js')
