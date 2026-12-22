"""Charts for the state science-fair deck. Reads only outputs/*.csv (current run)."""
import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'outputs')
CH = os.path.join(HERE, 'charts')
NAVY, TEAL, CORAL, GREY, INK = '#1B2A41', '#0E7C7B', '#D1495B', '#B8BEC6', '#2B2B2B'
plt.rcParams.update({'font.family': 'Calibri', 'font.size': 13, 'axes.edgecolor': '#9AA1A9',
                     'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK,
                     'axes.spines.top': False, 'axes.spines.right': False})

# ---- forest plot -------------------------------------------------------------
NICE = {'weight_kg': 'Weight (per 10 kg)', 'bmi': 'BMI (per 5 kg/m²)',
        'poverty_income_ratio': 'Income-to-poverty ratio (per 1)', 'age': 'Age (per 5 years)',
        'any_prior_fracture': 'Any prior fracture', 'years_since_menopause': 'Years since menopause (per 5)',
        'sleep_hrs': 'Sleep (per 1 hour)', 'ever_used_estrogen': 'Ever used estrogen',
        'alcohol_3plus': 'Alcohol 3+/day (vs <3)', 'parental_hip_fracture': 'Parent broke a hip',
        'alcohol_zero': 'Alcohol none (vs <3)', 'phq9_score': 'Depression score PHQ-9 (per 5)',
        'steroid_use': 'Oral steroid use', 'family_hx_osteoporosis': 'Family history of osteoporosis',
        'ever_smoked': 'Ever smoked', 'diabetes': 'Diabetes'}
t = pd.read_csv(os.path.join(OUT, 'clinical_predictor_table.csv'))
ci = t['95% CI'].str.strip('()').str.split('-', expand=True).astype(float)
t['lo'], t['hi'] = ci[0], ci[1]
t = t.sort_values('OR').reset_index(drop=True)
fig, ax = plt.subplots(figsize=(7.6, 6.2), dpi=200)
for i, r in t.iterrows():
    sig = r['Direction'] != 'ns'
    col = (TEAL if r['OR'] < 1 else CORAL) if sig else GREY
    ax.plot([r.lo, r.hi], [i, i], color=col, lw=3 if sig else 2, solid_capstyle='round')
    ax.plot(r.OR, i, 'o', color=col, ms=9 if sig else 7)
    ax.text(3.35, i, f"{r.OR:.2f}", va='center', ha='right', fontsize=12,
            color=INK if sig else '#7A828C', fontweight='bold' if sig else 'normal')
ax.axvline(1, color=INK, lw=1, ls='--')
ax.set_xscale('log'); ax.set_xlim(0.33, 3.4)
ax.set_xticks([0.4, 0.5, 0.7, 1, 1.5, 2, 3]); ax.set_xticklabels(['0.4', '0.5', '0.7', '1', '1.5', '2', '3'])
ax.minorticks_off()
ax.set_yticks(range(len(t))); ax.set_yticklabels([NICE[v] for v in t['Predictor']], fontsize=12)
ax.set_xlabel('Adjusted odds ratio for osteopenia or worse (log scale)')
ax.text(0.36, len(t) - 0.2, '← lower risk', color=TEAL, fontsize=12, fontweight='bold')
ax.text(2.0, len(t) - 0.2, 'higher risk →', color=CORAL, fontsize=12, fontweight='bold')
ax.set_ylim(-0.7, len(t) + 0.3)
fig.tight_layout(); fig.savefig(os.path.join(CH, 'forest.png')); plt.close(fig)

# ---- model vs comparators: delta with CI -------------------------------------
v = pd.read_csv(os.path.join(OUT, 'nested_cv_verdict.csv'))
rows = []
for _, r in v.iterrows():
    lo, hi = [float(x) for x in r['95% CI'].strip('[]').split(',')]
    tgt = 'Osteopenia+' if '-1.0' in r['Target'] else 'Osteoporosis'
    comp = 'OST formula' if 'OST' in r['Comparator'] else 'Weight alone'
    rows.append((f"{tgt}\nvs {comp}", r['Delta vs comparator'], lo, hi))
fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=200)
for i, (lab, d, lo, hi) in enumerate(rows[::-1]):
    ax.plot([lo, hi], [i, i], color=NAVY, lw=3, solid_capstyle='round')
    ax.plot(d, i, 'o', color=TEAL if lo > 0 else CORAL, ms=11, zorder=3)   # teal = CI clears zero
    ax.text(hi + 0.003, i, f"{d:+.3f}  [{lo:+.3f}, {hi:+.3f}]", va='center', fontsize=12,
            fontweight='bold' if lo > 0 else 'normal')
ax.axvline(0, color=INK, lw=1.2, ls='--')
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=12)
ax.set_xlim(-0.03, 0.095)
ax.set_xlabel('Gain in AUC over the comparator (95% bootstrap CI)')
ax.text(0.0012, len(rows) - 0.55, 'zero line = no gain', ha='left', fontsize=11, color='#5A6270')
ax.set_ylim(-0.5, len(rows) - 0.4)
fig.tight_layout(); fig.savefig(os.path.join(CH, 'delta_vs_ost.png')); plt.close(fig)

# ---- pre-specified arms ------------------------------------------------------
a = pd.read_csv(os.path.join(OUT, 'prespecified_arms.csv'))
a = a[a['95% CI'].str.startswith('[')]
lab = {'C': 'Vitamin D + calcium intake', 'D': 'Blood vitamin D level', 'E': 'Rheumatoid arthritis',
       'F': 'Depression (PHQ-9 ≥ 10)', 'I': 'Physical activity (MET + sitting)',
       'I2': 'Exercise minutes + sitting', 'J': 'Sleep in 5 bands'}
fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=200)
for i, (_, r) in enumerate(a.iloc[::-1].iterrows()):
    lo, hi = [float(x) for x in r['95% CI'].strip('[]').split(',')]
    key = r['Arm'].split(':')[0]
    ax.plot([lo, hi], [i, i], color=NAVY, lw=3, solid_capstyle='round')
    ax.plot(r['Delta AUC'], i, 'o', color=TEAL if r['Verdict'] == 'Adds signal' else GREY, ms=10, zorder=3)
    ax.text(0.0125, i, f"{r['Delta AUC']:+.3f}", va='center', fontsize=12)
ax.set_yticks(range(len(a))); ax.set_yticklabels([lab[x.split(':')[0]] for x in a['Arm'].iloc[::-1]], fontsize=12)
ax.axvline(0, color=INK, lw=1.2, ls='--')
ax.set_xlim(-0.012, 0.016)
ax.set_xlabel('Change in AUC when the variable is added (95% CI)')
fig.tight_layout(); fig.savefig(os.path.join(CH, 'arms.png')); plt.close(fig)
print('charts written')
