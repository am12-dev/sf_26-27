"""What-if: rerun the full pipeline with women already treated for (b), or diagnosed with (c),
osteoporosis removed after the menopause gate. Does not change OsteoporosisML.py.

    python treated_exclusion_analysis.py b     # exclude women treated / prescribed medication
    python treated_exclusion_analysis.py c     # exclude every woman with a prior diagnosis

Outputs go to outputs/treated_exclusion/option_<b|c>/ (the run log is written by redirecting
stdout to run_log.txt in that folder). Self-report items, NHANES OSQ:
  OSQ060  "Ever told by a doctor you had osteoporosis?"            all cycles
  OSQ070  "Treated for osteoporosis?"                              2005-2010
  OSQ072  "Prescribed medication for osteoporosis?"                2013-2020
"""
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import OsteoporosisML as om  # noqa: E402

OSQ_FILES = {'2005_2006': 'OSQ_D', '2007_2008': 'OSQ_E', '2009_2010': 'OSQ_F',
             '2013_2014': 'OSQ_H', '2017_2020': 'P_OSQ'}


def yes(v):
    s = str(v).strip().lower()
    if s.endswith('.0'):
        s = s[:-2]
    if s in ('yes', '1'):
        return 1.0
    if s in ('no', '2'):
        return 0.0
    return np.nan


def load_osq():
    frames = []
    for cyc, f in OSQ_FILES.items():
        d = pd.read_csv(os.path.join(om.DATA_DIR, cyc, f + '.csv'), low_memory=False)
        tx = 'OSQ070' if 'OSQ070' in d.columns else 'OSQ072'
        frames.append(pd.DataFrame({'SEQN': d['SEQN'],
                                    'told_osteoporosis': d['OSQ060'].map(yes),
                                    'treated_osteoporosis': d[tx].map(yes)}))
    return pd.concat(frames, ignore_index=True)


def make_gate(option):
    orig = om.apply_menopause_gate

    def gate_and_exclude(df):
        out = orig(df)                      # unchanged; still asserts the cohort counts
        out = out.merge(load_osq(), on='SEQN', how='left')
        told = out['told_osteoporosis'] == 1
        treated = out['treated_osteoporosis'] == 1
        excl = treated if option == 'b' else (told | treated)
        om.print_section(f'WHAT-IF ({option}): EXCLUDE WOMEN '
                         + ('TREATED FOR OSTEOPOROSIS' if option == 'b'
                            else 'ALREADY DIAGNOSED / TREATED'))
        print(f"  told osteoporosis          {int(told.sum()):>4}")
        print(f"  treated / prescribed med   {int(treated.sum()):>4}")
        print(f"  either (excluded)          {int(excl.sum()):>4}")
        print(f"  OSQ060 missing             {int(out['told_osteoporosis'].isna().sum()):>4}")
        ex = out[excl]
        print(f"  excluded women: T<=-1.0 {int(ex['at_risk'].sum())}  "
              f"T<=-2.5 {int(ex['osteoporosis'].sum())}  mean T {ex['t_score'].mean():+.2f}")
        print("  excluded by cycle: " + "  ".join(
            f"{c}={n}" for c, n in ex['survey_cycle'].value_counts().sort_index().items()))
        kept = out[~excl].drop(columns=['told_osteoporosis', 'treated_osteoporosis']).copy()
        print(f"\n  NEW cohort n = {len(kept):,}   T<=-1.0: {int(kept['at_risk'].sum())} "
              f"({kept['at_risk'].mean():.1%})   T<=-2.5: {int(kept['osteoporosis'].sum())} "
              f"({kept['osteoporosis'].mean():.1%})")
        return kept

    return gate_and_exclude


if __name__ == '__main__':
    opt = sys.argv[1].lower() if len(sys.argv) > 1 else 'b'
    assert opt in ('b', 'c'), 'option must be b or c'
    dest = os.path.join(HERE, 'outputs', 'treated_exclusion', f'option_{opt}')
    om.OUT_DIR = dest
    om.PROC_DIR = os.path.join(dest, 'processed')
    os.makedirs(om.PROC_DIR, exist_ok=True)
    om.apply_menopause_gate = make_gate(opt)
    om.main()
