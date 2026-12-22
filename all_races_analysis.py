"""Exploratory: the headline model re-run on postmenopausal women of ALL races/ethnicities.

Separate from OsteoporosisML.py on purpose; nothing here changes the published pipeline.
It imports the main script's functions so loading, decoding, derived variables, the
feature allowlist and nested model selection are identical. Only three things differ:

  1. The race filter is removed (all RIDRETH1 groups, women 50-65, femoral-neck DXA).
  2. The cohort-size asserts that pin the published NH White cohort are skipped.
  3. Outputs go to outputs/all_races/, so no published table is overwritten.

Question answered: does pooling all racial/ethnic groups raise the nested-CV AUC?
Because pooling changes the case mix, an AUC comparison across cohorts is not
apples-to-apples. So the script also reports:
  - OST and weight alone in the same pooled cohort (the bar to clear),
  - the pooled model scored on NH White women only (does more training data help the
    original population?),
  - per-group AUC, and a variant that adds race indicators as predictors.

T-scores use the same NHANES III white-female reference for every group, as the ISCD
recommends for US practice.
"""
import os
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

import OsteoporosisML as om

OUT = os.path.join(om.OUT_DIR, 'all_races')

RACE_MAP = {  # RIDRETH1 labels (2005-2014 CSVs) and numeric codes (P_ files)
    'mexican american': 'Mexican American', '1': 'Mexican American',
    'other hispanic': 'Other Hispanic', '2': 'Other Hispanic',
    'non-hispanic white': 'NH White', '3': 'NH White',
    'non-hispanic black': 'NH Black', '4': 'NH Black',
    'other race - including multi-racial': 'Other/Multiracial',
    '5': 'Other/Multiracial',
}
RACE_DUMMIES = ['race_nh_black', 'race_mexican_american', 'race_other_hispanic',
                'race_other_multi']   # reference = NH White


def norm_race(v):
    s = str(v).strip().lower()
    if s.endswith('.0'):
        s = s[:-2]
    if s.startswith('other race'):
        return 'Other/Multiracial'
    return RACE_MAP.get(s, np.nan)


def build_cohort():
    supp = om.load_supplements()
    day2 = om.load_day2_dietary()
    df = om.load_and_merge_cycles()

    om.print_section('ALL-RACES COHORT FILTERS (no race restriction)')
    n0 = len(df)
    df = df[df['RIAGENDR'].astype(str).str.lower().isin(['female', '2', '2.0'])].copy()
    n1 = len(df)
    df = df[(df['RIDAGEYR'] >= 50) & (df['RIDAGEYR'] <= 65)].copy()
    n2 = len(df)
    df = df[df['DXXNKBMD'].notna()].copy()
    n3 = len(df)
    for label, n in [('respondents', n0), ('female', n1), ('aged 50-65', n2),
                     ('femoral-neck DXA result', n3)]:
        print(f"  {label:<28} {n:>7,}")
    df['race'] = df['RIDRETH1'].map(norm_race)
    unmapped = df.loc[df['race'].isna(), 'RIDRETH1'].unique()
    assert len(unmapped) == 0, f"Unmapped RIDRETH1 values: {unmapped}"

    df = om.audit_duplicates(df)          # same no-duplicate guarantee as the main run
    df = om.compute_tscores(df)

    om.print_section('MENOPAUSE GATE (same rule, no published-count asserts)')
    post = df['RHQ031'] == 0.0
    print(f"  postmenopausal kept {int(post.sum()):,}   still cycling "
          f"{int((df['RHQ031'] == 1.0).sum()):,}   unknown {int(df['RHQ031'].isna().sum()):,}")
    df = df[post].copy()
    df['postmenopausal'] = 1.0

    df = om.compute_menopause_variables(df)
    df = om.compute_estrogen_variables(df)
    df = om.compute_derived_variables(df, supp, day2)
    df = df.rename(columns=om.RENAME)     # rename only; do NOT overwrite the published CSV
    df = df.reset_index(drop=True)
    return df


def auc(y, s):
    y = np.asarray(y)
    return roc_auc_score(y, s) if 0 < y.sum() < len(y) else np.nan


def evaluate(X, df, target, label, variant):
    y = df[target].to_numpy()
    oof, chosen, outer = om.nested_cv_selection(X, y, df['t_score'].to_numpy())
    # Folds can pick a classifier (probability 0-1) or a regressor (negated T-score);
    # pool only after ranking within fold, exactly as the main pipeline does. Skipping
    # this step mis-scored the no-race osteopenia+ run as 0.712 instead of 0.757.
    oof = om.rank_within_folds(oof, outer, len(y))
    nested = roc_auc_score(y, oof)
    print(f"\n  [{variant}] {label}: n {len(y):,}  events {int(y.sum()):,}  "
          f"nested AUC {nested:.3f}")
    print(f"    model chosen per outer fold: {chosen}")
    rows = []
    for name, s in om.compute_baselines(df).items():
        d, lo, hi, p = om.bootstrap_delta_auc(y, oof, s)
        verdict = 'model better' if lo > 0 else ('comparator better' if hi < 0
                                                 else 'not separable')
        print(f"    vs {name:<24} {auc(y, s):.3f}   delta {d:+.3f} [{lo:+.3f}, {hi:+.3f}]"
              f"   {verdict}")
        rows.append({'Variant': variant, 'Target': label, 'n': len(y),
                     'Events': int(y.sum()), 'Nested AUC': round(nested, 3),
                     'Comparator': name, 'Comparator AUC': round(auc(y, s), 3),
                     'Delta': round(d, 3), '95% CI': f"[{lo:+.3f}, {hi:+.3f}]",
                     'p (one-sided)': round(p, 3), 'Verdict': verdict})
    ost = om.compute_baselines(df)['OST  0.2x(weight-age)']
    groups = []
    for g, idx in df.groupby('race').groups.items():
        idx = np.asarray(idx)
        groups.append({'Variant': variant, 'Target': label, 'Group': g,
                       'n': len(idx), 'Events': int(y[idx].sum()),
                       'Model AUC (pooled OOF)': round(auc(y[idx], oof[idx]), 3),
                       'OST AUC': round(auc(y[idx], ost[idx]), 3)})
    g = pd.DataFrame(groups).sort_values('n', ascending=False)
    print(g[['Group', 'n', 'Events', 'Model AUC (pooled OOF)', 'OST AUC']]
          .to_string(index=False))
    return pd.DataFrame(rows), g


def main():
    os.makedirs(OUT, exist_ok=True)
    om.setup_directories()
    df = build_cohort()

    om.print_section('COHORT BY RACE/ETHNICITY')
    tab = df.groupby('race').agg(n=('at_risk', 'size'),
                                 osteopenia_plus=('at_risk', 'sum'),
                                 osteoporosis=('osteoporosis', 'sum'),
                                 mean_T=('t_score', 'mean'),
                                 mean_weight=('weight_kg', 'mean')).round(2)
    tab['pct_osteopenia_plus'] = (tab['osteopenia_plus'] / tab['n'] * 100).round(1)
    tab['pct_osteoporosis'] = (tab['osteoporosis'] / tab['n'] * 100).round(1)
    print(tab.sort_values('n', ascending=False).to_string())
    tab.to_csv(os.path.join(OUT, 'cohort_by_race.csv'))

    encoded = om.encode_features(df)
    X = om.build_feature_matrix(encoded, om.FEATURE_GROUPS)      # same 16 inputs
    Xr = X.copy()
    for col, g in zip(RACE_DUMMIES, ['NH Black', 'Mexican American', 'Other Hispanic',
                                     'Other/Multiracial']):
        Xr[col] = (df['race'] == g).astype(float).to_numpy()

    verdicts, groups = [], []
    for target, label in [('at_risk', 'Osteopenia+ (T<=-1.0)'),
                          ('osteoporosis', 'Osteoporosis (T<=-2.5)')]:
        om.print_section(f'NESTED CV, ALL RACES — {label}')
        for Xv, variant in [(X, 'A: same 16 inputs'), (Xr, 'B: 16 inputs + race')]:
            v, g = evaluate(Xv, df, target, label, variant)
            verdicts.append(v)
            groups.append(g)

    verdict = pd.concat(verdicts, ignore_index=True)
    bygroup = pd.concat(groups, ignore_index=True)
    verdict.to_csv(os.path.join(OUT, 'nested_cv_verdict_all_races.csv'), index=False)
    bygroup.to_csv(os.path.join(OUT, 'auc_by_race.csv'), index=False)

    om.print_section('DONE')
    print("  Published NH White nested AUCs for reference: 0.747 (T<=-1.0), 0.786 (T<=-2.5)")
    print(f"  Tables written to {os.path.relpath(OUT, om.BASE_DIR)}")


if __name__ == '__main__':
    main()
