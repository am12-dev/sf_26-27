"""Fit the patient web tool's model and export its parameters to model_params.json / .js.

Model: the same 15 predictors (16 columns) and the same pipeline as the main analysis
(median imputation -> standard scaling -> L2 logistic regression), but WITHOUT
class_weight='balanced', so the output is a calibrated probability. This is the model
used for the temporal-calibration check (slope 1.01 on 2017-2020).

Target: osteopenia or worse (T <= -1.0). Fitted on all 2,820 women; the reported
performance comes from 5-fold out-of-fold predictions on the same seed and folds style
as the main pipeline.

Run from the repo root:  python web_tool/export_model.py
"""
import json
import os
import sys

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import OsteoporosisML as om  # noqa: E402

FEATURES = [c for cols in om.FEATURE_GROUPS.values() for c in cols]
assert len(FEATURES) == 16, FEATURES
assert not set(FEATURES) & om.BMD_DENYLIST

cohort = pd.read_csv(os.path.join(ROOT, 'data', 'processed', 'analysis_cohort_postmenopausal.csv'))
assert len(cohort) == 2820, len(cohort)
X = om.encode_features(cohort)[FEATURES]
y = cohort['at_risk'].astype(int).to_numpy()
assert y.sum() == 1453, y.sum()

def pipe():
    return Pipeline([('imputer', SimpleImputer(strategy='median')),
                     ('scaler', StandardScaler()),
                     ('model', LogisticRegression(max_iter=1000, random_state=om.SEED))])

# ---- honest performance: 5-fold out-of-fold predictions
cv = StratifiedKFold(5, shuffle=True, random_state=om.SEED)
oof = cross_val_predict(pipe(), X, y, cv=cv, method='predict_proba')[:, 1]
auc = roc_auc_score(y, oof)
brier = brier_score_loss(y, oof)
ost = 0.2 * (cohort['weight_kg'] - cohort['age'])
ok = ost.notna().to_numpy()
ost_auc = roc_auc_score(y[ok], -ost[ok])   # OST needs weight; 0.2% have none
auc_same = roc_auc_score(y[ok], oof[ok])
logit = np.log(oof / (1 - oof))
slope = LogisticRegression(C=1e6).fit(logit.reshape(-1, 1), y).coef_[0, 0]

bands = []
for lo, hi, lab in [(0, .3, 'Under 30%'), (.3, .5, '30-50%'), (.5, .7, '50-70%'), (.7, 1.01, '70%+')]:
    m = (oof >= lo) & (oof < hi)
    bands.append(dict(band=lab, n=int(m.sum()), predicted=round(float(oof[m].mean()), 3),
                      observed=round(float(y[m].mean()), 3)))

op = cohort['osteoporosis'].astype(int).to_numpy()
thresholds = []
for t in (0.30, 0.35, 0.40, 0.50):
    f = oof >= t
    thresholds.append(dict(threshold=t, flagged=int(f.sum()),
                           sensitivity=round(float(y[f].sum() / y.sum()), 3),
                           ppv=round(float(y[f].mean()), 3),
                           osteoporosis_found=int(op[f].sum()), osteoporosis_total=int(op.sum())))

# ---- final model on all women
final = pipe().fit(X, y)
imp, sc, lr = final.named_steps['imputer'], final.named_steps['scaler'], final.named_steps['model']
params = dict(
    description='Osteopenia-or-worse (T <= -1.0) risk, unweighted L2 logistic regression, '
                'NHANES 2005-March 2020, 2,820 postmenopausal women aged 50-65, all races, no race input.',
    target='at_risk (T <= -1.0)',
    intercept=float(lr.intercept_[0]),
    features={f: dict(median=float(imp.statistics_[i]), mean=float(sc.mean_[i]),
                      scale=float(sc.scale_[i]), coef=float(lr.coef_[0, i]))
              for i, f in enumerate(FEATURES)},
    referral_threshold=0.35,
    performance=dict(n=int(len(y)), cases=int(y.sum()), oof_auc=round(auc, 3),
                     ost_auc=round(ost_auc, 3), oof_auc_same_women_as_ost=round(auc_same, 3), n_with_weight=int(ok.sum()), brier=round(brier, 3),
                     calibration_slope=round(float(slope), 2),
                     mean_predicted=round(float(oof.mean()), 3), observed=round(float(y.mean()), 3),
                     bands=bands, thresholds=thresholds),
)
with open(os.path.join(HERE, 'model_params.json'), 'w') as fh:
    json.dump(params, fh, indent=2)
print(json.dumps(params['performance'], indent=2))
print('intercept', round(params['intercept'], 4))
for f, v in params['features'].items():
    print(f'  {f:24s} median {v["median"]:8.3f}  coef/SD {v["coef"]:+.3f}')

# ---- write the self-contained web page
perf = params['performance']
b = {x['band']: x for x in perf['bands']}
t35 = next(x for x in perf['thresholds'] if x['threshold'] == 0.35)
html = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
for k, v in {
    '__MODEL_PARAMS__': json.dumps({k: params[k] for k in ('intercept', 'features', 'referral_threshold')}),
    '__N__': f"{perf['n']:,}", '__AUC__': f"{perf['oof_auc']:.2f}", '__AUCPCT__': str(round(perf['oof_auc'] * 100)),
    '__B2P__': str(round(b['30-50%']['predicted'] * 100)), '__B2O__': str(round(b['30-50%']['observed'] * 100)),
    '__B4P__': str(round(b['70%+']['predicted'] * 100)), '__B4O__': str(round(b['70%+']['observed'] * 100)),
    '__SENS__': str(round(t35['sensitivity'] * 100)), '__OPF__': str(t35['osteoporosis_found']),
    '__OPT__': str(t35['osteoporosis_total']),
}.items():
    assert k in html, k
    html = html.replace(k, v)
assert '__' not in html.split('<script>')[0], 'unfilled placeholder'
with open(os.path.join(HERE, 'bone_density_check.html'), 'w', encoding='utf-8') as fh:
    fh.write(html)
print('wrote bone_density_check.html')

# ---- self-check: the page's formula must reproduce sklearn's probabilities
def page_formula(row):
    z = params['intercept']
    for f, q in params['features'].items():
        v = q['median'] if pd.isna(row[f]) else row[f]
        z += q['coef'] * (v - q['mean']) / q['scale']
    return 1 / (1 + np.exp(-z))
mine = X.apply(page_formula, axis=1).to_numpy()
assert np.allclose(mine, final.predict_proba(X)[:, 1], atol=1e-9)
print('page formula matches sklearn on all', len(X), 'women')
