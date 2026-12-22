"""Generate the plain-language explainer on how much each risk factor counts (Word .docx).

Answers the specialist's question on the detection manuscript: "how much weightage was
given to each individual risk factor?" Written for a clinical reader. Odds ratios,
permutation importance and ablation results are read from the committed pipeline outputs;
the worked examples (risk for a typical woman, kilogram equivalents) are computed here
from the same 15-factor logistic regression on the same 2,820 women of all races.

    python extra_reading/build_risk_factor_explainer.py

Dependency: python-docx (installed separately; not used by OsteoporosisML.py).
"""
import importlib.util
import os
import sys
import warnings

import numpy as np
import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
OUTS = os.path.join(REPO, 'outputs')
OUT = os.path.join(HERE, 'Risk_Factor_Weights_Explained.docx')

ACCENT = RGBColor(0x0E, 0x53, 0x60)
MUTED = RGBColor(0x55, 0x5F, 0x6A)
GREY_FILL = 'EEF1F3'
KEY_FILL = 'E3F0F2'

# --- numbers --------------------------------------------------------------------------
sys.stdout.reconfigure(encoding='utf-8')
spec = importlib.util.spec_from_file_location('osteo', os.path.join(REPO, 'OsteoporosisML.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
from sklearn.linear_model import LogisticRegression  # noqa: E402

df = pd.read_csv(os.path.join(REPO, 'data', 'processed', 'analysis_cohort_postmenopausal.csv'))
X = m.build_feature_matrix(m.encode_features(df), m.FEATURE_GROUPS)
y = df['at_risk'].to_numpy()
cols = list(X.columns)
inc = {c: m._clinical_increment(X, c)[0] for c in cols}

clin = pd.read_csv(os.path.join(OUTS, 'clinical_predictor_table.csv')).set_index('Predictor')
drop1 = pd.read_csv(os.path.join(OUTS, 'model_variable_ablation_osteopenia.csv')).set_index('Variable')
block = pd.read_csv(os.path.join(OUTS, 'model_block_ablation_osteopenia.csv'))
verdict = pd.read_csv(os.path.join(OUTS, 'nested_cv_verdict.csv'))


def slopes(class_weight):
    p = m._pipe(LogisticRegression(max_iter=1000, random_state=m.SEED,
                                   class_weight=class_weight)).fit(X, y)
    return p, dict(zip(cols, p.named_steps['model'].coef_[0] / p.named_steps['scaler'].scale_))


# The published odds ratios come from the class-balanced model; its slopes give the
# kilogram equivalents. Balancing shifts the intercept, so probabilities for the worked
# example come from the unweighted fit (its odds ratios agree to within about 0.05).
_, b_bal = slopes('balanced')
lr_unw, _ = slopes(None)
h2 = float((X['weight_kg'] / X['bmi']).median())          # height squared, m^2
per_kg = b_bal['weight_kg'] + b_bal['bmi'] / h2             # weight with BMI moving too
or_10kg_realistic = np.exp(10 * per_kg)
kg_equiv = {c: abs(b_bal[c] * inc[c] / per_kg)
            for c in ['age', 'any_prior_fracture', 'family_hx_osteoporosis', 'years_since_menopause']}

ref = X.median().copy()
for c in ['ever_used_estrogen', 'diabetes', 'ever_smoked', 'any_prior_fracture', 'steroid_use',
          'parental_hip_fracture', 'family_hx_osteoporosis', 'alcohol_zero', 'alcohol_3plus']:
    ref[c] = 0.0


def risk(**changes):
    r = ref.copy()
    for k, v in changes.items():
        r[k] = v
    if 'weight_kg' in changes and 'bmi' not in changes:
        r['bmi'] = r['weight_kg'] / h2
    return float(lr_unw.predict_proba(pd.DataFrame([r])[cols])[0, 1])


base = risk()
prev = float(y.mean())
sd_wt = float(X['weight_kg'].std())
pct_fx = float(df['any_prior_fracture'].mean())
pct_fam = float(df['family_hx_osteoporosis'].mean())
pir_mean = float(df['poverty_income_ratio'].mean())
r_age_ysm = float(X['age'].corr(X['years_since_menopause']))
r_wt_bmi = float(X['weight_kg'].corr(X['bmi']))
height = float(np.sqrt(h2))
pct = lambda p: f'{100 * p:.0f}%'                       # noqa: E731
pp = lambda p: f'{100 * (p - base):+.0f} points'.replace('-', '−')  # noqa: E731
neg = lambda s: s.replace('-', '−')                    # noqa: E731

# --- document helpers ------------------------------------------------------------------
doc = Document()
for s in doc.sections:
    s.page_width, s.page_height = Inches(8.5), Inches(11)
    s.left_margin = s.right_margin = Inches(0.9)
    s.top_margin = s.bottom_margin = Inches(0.8)
st = doc.styles['Normal']
st.font.name = 'Calibri'
st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.1
for name, size, before in [('Title', 20, 0), ('Heading 1', 14, 16), ('Heading 2', 12, 10)]:
    h = doc.styles[name]
    h.font.name = 'Calibri'
    h.font.size = Pt(size)
    h.font.bold = True
    h.font.color.rgb = ACCENT
    h.paragraph_format.space_before = Pt(before)
    h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.keep_with_next = True


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear')
    sh.set(qn('w:color'), 'auto')
    sh.set(qn('w:fill'), fill)
    tcPr.append(sh)


def runs(p, text):
    """**bold** spans inside a string."""
    for i, part in enumerate(text.split('**')):
        if part:
            p.add_run(part).bold = (i % 2 == 1)
    return p


def para(text, after=6, italic=False, color=None, size=None):
    p = runs(doc.add_paragraph(), text)
    p.paragraph_format.space_after = Pt(after)
    for r in p.runs:
        r.italic = italic or r.italic
        if color:
            r.font.color.rgb = color
        if size:
            r.font.size = Pt(size)
    return p


def bullet(text):
    p = runs(doc.add_paragraph(style='List Bullet'), text)
    p.paragraph_format.space_after = Pt(3)
    return p


def table(headers, rows, widths, shaded_rows=(), key_rows=(), size=9.5):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.text = ''
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(size)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, '0E5360')
    for k, row in enumerate(rows):
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ''
            p = runs(cells[i].paragraphs[0], str(val))
            p.paragraph_format.space_after = Pt(1)
            for r in p.runs:
                r.font.size = Pt(size)
            if k in shaded_rows:
                shade(cells[i], GREY_FILL)
            if k in key_rows:
                shade(cells[i], KEY_FILL)
    for i, w in enumerate(widths):
        for row in t.rows:
            row.cells[i].width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t


def boxed(title, lines):
    t = doc.add_table(rows=1, cols=1)
    t.style = 'Table Grid'
    c = t.rows[0].cells[0]
    c.width = Inches(6.7)
    shade(c, KEY_FILL)
    c.text = ''
    r = c.paragraphs[0].add_run(title)
    r.bold = True
    r.font.color.rgb = ACCENT
    for line in lines:
        p = runs(c.add_paragraph(style='List Bullet'), line)
        p.paragraph_format.space_after = Pt(2)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def fmt_or(f):
    row = clin.loc[f]
    return f"{row['OR']:.2f}", row['95% CI'].strip('()').replace('-', '–')


# --- content ---------------------------------------------------------------------------
doc.add_paragraph('How Much Does Each Risk Factor Count?', style='Title')
para('A plain-language guide to the statistics in the draft manuscript '
     '"Machine-Learning Identification of Low Bone Mineral Density from Primary-Care-Available '
     'Information in Postmenopausal Women Aged 50–65"', italic=True, color=MUTED, after=2)
para('All results are for the 2,820 postmenopausal women of all races in the study and the outcome '
     '"osteopenia or worse" (lowest hip T-score ≤ −1.0), unless stated otherwise.',
     italic=True, color=MUTED, size=10)

wt_or, wt_ci = fmt_or('weight_kg')
fr_or, fr_ci = fmt_or('any_prior_fracture')
es_or, es_ci = fmt_or('ever_used_estrogen')
ag_or, ag_ci = fmt_or('age')
pi_or, pi_ci = fmt_or('poverty_income_ratio')
body = block[block['Test'].str.startswith('drop body size')].iloc[0]
keep2 = block[block['Test'].str.startswith('KEEP only age + weight')].iloc[0]

boxed('The short answer', [
    f"**Body weight carries most of the weight.** Each extra 10 kg roughly halves the odds of "
    f"osteopenia or worse (odds ratio {wt_or}).",
    f"**Five other factors have a reliable, independent effect:** a prior fracture (odds ratio {fr_or}), "
    "a family history of osteoporosis, older age, more years since menopause and, just, a higher "
    "depression score.",
    "**BMI also shows an odds ratio above 1, but that is a statistical leftover** of its close link "
    "with weight (Section 6), not a real risk.",
    "**The other eight factors had no measurable independent effect** once those were known. Estrogen "
    "use and income, which looked protective in the earlier White-only analysis, have no reliable "
    "effect once women of all races are included.",
    f"**Body size is nearly the whole model.** Removing weight and BMI drops the model's accuracy "
    f"(AUC) from {body['Full panel AUC']:.3f} to {body['Reduced AUC']:.3f}. A model with only age "
    f"and weight scores {keep2['Reduced AUC']:.3f}.",
])

doc.add_heading('1. How the model weighs risk factors', level=1)
para("The model is a **logistic regression**, the same method used to build many clinical risk "
     "scores. It gives each risk factor one number, its weight. That weight is reported as an "
     "**odds ratio (OR)**: how much the odds of osteopenia or worse change when that factor "
     "changes, with all the other factors held constant. That is what \"adjusted\" means.")
bullet("An OR of **1** means no effect. Above 1 means higher risk; below 1 means lower risk.")
bullet("The **95% confidence interval (CI)** shows how precise the estimate is. If the interval "
       "includes 1, we can't be confident the factor has any effect.")
bullet("Weights for continuous factors are given per clinically sensible step, for example per "
       "10 kg of weight or per 5 years of age.")
para("We also tried four machine-learning methods: random forest, two boosted-tree methods "
     "and elastic-net regression. Tree methods don't assign one fixed weight per factor. None of "
     "them predicted better than logistic regression, so the logistic regression weights below are "
     "a fair summary of what the models learned.")

doc.add_heading('2. The weight of each risk factor', level=1)
para("**Table 1. Adjusted odds ratios for osteopenia or worse** (all 15 factors in one model)",
     after=3)
labels = {
    'weight_kg': ('Body weight', 'per 10 kg more', 'Each extra 10 kg roughly halves the odds'),
    'any_prior_fracture': ('Prior fracture', 'yes vs no', 'About twice the odds'),
    'family_hx_osteoporosis': ('Family history of osteoporosis', 'yes vs no', 'About 1.4 times the odds'),
    'age': ('Age', 'per 5 years older', 'About 22% higher odds per 5 years'),
    'years_since_menopause': ('Years since menopause', 'per 5 years', 'About 7% higher odds per 5 years'),
    'phq9_score': ('Depression score (PHQ-9)', 'per 5 points', 'About 10% higher odds; interval just reaches 1'),
    'bmi': ('BMI', 'per 5 kg/m²', 'Statistical leftover of weight, not a real risk (Section 6)'),
    'parental_hip_fracture': ('Parental hip fracture', 'yes vs no', 'No reliable effect'),
    'ever_used_estrogen': ('Ever used estrogen', 'yes vs no', 'No reliable effect (was protective in White-only data)'),
    'poverty_income_ratio': ('Household income*', 'per 1 unit higher', 'No effect (was protective in White-only data)'),
    'steroid_use': ('Oral steroid use', 'yes vs no', 'No reliable effect'),
    'ever_smoked': ('Ever smoked', 'yes vs no', 'No reliable effect'),
    'sleep_hrs': ('Sleep', 'per 1 hour more', 'No reliable effect'),
    'diabetes': ('Diabetes', 'yes vs no', 'No reliable effect; interval just includes 1'),
    'alcohol_3plus': ('Alcohol, 3+ drinks/day', 'vs fewer than 3', 'No reliable effect'),
    'alcohol_zero': ('Alcohol, none', 'vs fewer than 3', 'No reliable effect'),
}
order = list(labels)
rows = []
for f in order:
    o, ci = fmt_or(f)
    name, unit, meaning = labels[f]
    reliable = clin.loc[f, 'Direction'] != 'ns'
    rows.append([f'**{name}**' if reliable else name, unit,
                 f'**{o}**' if reliable else o, ci, meaning])
n_rel = int((clin['Direction'] != 'ns').sum())
table(['Risk factor', 'Step', 'Odds ratio', '95% CI', 'What it means'], rows,
      [1.75, 1.15, 0.8, 0.95, 2.05], shaded_rows=range(n_rel, len(rows)))
para(f"Bold, unshaded rows: the {n_rel} factors whose confidence interval excludes 1. Shaded rows: "
     "factors with no reliable independent effect. Their point estimates shouldn't be interpreted.",
     size=9.5, color=MUTED, after=2)
para("*Household income is the NHANES poverty-income ratio: family income divided by the federal "
     f"poverty line (1 = at the poverty line; the study average was {pir_mean:.1f}).", size=9.5, color=MUTED)
import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
fig_rows = []
for f in order:
    lo_or, hi_or = (float(v) for v in clin.loc[f, '95% CI'].strip('()').split('-'))
    fig_rows.append((f"{labels[f][0]} ({labels[f][1]})", clin.loc[f, 'OR'], lo_or, hi_or,
                     clin.loc[f, 'Direction'] != 'ns'))
fig, ax = plt.subplots(figsize=(7.2, 5.4), dpi=200)
for i, (lab, o, lo_or, hi_or, rel) in enumerate(reversed(fig_rows)):
    col = '#0E5360' if rel else '#A7B0B7'
    ax.plot([lo_or, hi_or], [i, i], color=col, lw=2.2 if rel else 1.6, solid_capstyle='round')
    ax.plot(o, i, 'o', color=col, ms=7 if rel else 5.5)
ax.axvline(1, color='#8A2E10', ls='--', lw=1)
ax.set_xscale('log')
ax.set_xticks([0.4, 0.5, 0.7, 1, 1.5, 2, 3])
ax.set_xticklabels(['0.4', '0.5', '0.7', '1', '1.5', '2', '3'])
ax.minorticks_off()
ax.set_yticks(range(len(fig_rows)))
ax.set_yticklabels([r[0] for r in reversed(fig_rows)], fontsize=9)
for t, r in zip(ax.get_yticklabels(), reversed(fig_rows)):
    t.set_color('#1F2A30' if r[4] else '#7A848B')
    t.set_fontweight('bold' if r[4] else 'normal')
ax.set_xlabel('Adjusted odds ratio (log scale)', fontsize=9.5)
ax.text(0.97, len(fig_rows) - 0.3, 'higher risk →', ha='right', va='top', fontsize=8.5, color='#55606A',
        transform=ax.get_yaxis_transform())
ax.text(0.03, len(fig_rows) - 0.3, '← lower risk', ha='left', va='top', fontsize=8.5, color='#55606A',
        transform=ax.get_yaxis_transform())
for side in ['top', 'right']:
    ax.spines[side].set_visible(False)
ax.grid(axis='x', color='#E3E7EA', lw=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig_path = os.path.join(HERE, 'figures', 'fig_risk_factor_odds_ratios.png')
os.makedirs(os.path.dirname(fig_path), exist_ok=True)
fig.savefig(fig_path)
plt.close(fig)
doc.add_picture(fig_path, width=Inches(6.2))
para("Figure 1. The odds ratios from Table 1 with their 95% confidence intervals. Dark: reliable "
     "effect. Grey: the interval crosses 1 (dashed line), so there is no reliable effect.",
     italic=True, size=9.5, color=MUTED)

doc.add_heading('3. Putting the factors on one scale: kilograms of body weight', level=1)
para("Odds ratios for different factors are hard to compare because their steps differ. One way "
     "to compare them is to ask how much lower body weight would raise risk by the same amount.")
para("**Table 2. Each reliable factor expressed as an equivalent change in body weight**", after=3)
table(['A woman who…', 'has the same added risk as being…'], [
    ['is 5 years older', f"about {kg_equiv['age']:.0f} kg lighter"],
    ['has had a prior fracture', f"about {kg_equiv['any_prior_fracture']:.0f} kg lighter"],
    ['has a family history of osteoporosis', f"about {kg_equiv['family_hx_osteoporosis']:.0f} kg lighter"],
    ['is 5 years further past menopause', f"about {kg_equiv['years_since_menopause']:.0f} kg lighter"],
], [3.3, 3.3])
para(f"These figures let BMI change along with weight, as it would for a woman of average height "
     f"({height:.2f} m). On that basis, 10 kg more weight gives an odds ratio of {or_10kg_realistic:.2f}, "
     f"slightly weaker than the {wt_or} in Table 1, which holds BMI fixed.",
     size=9.5, color=MUTED)

doc.add_heading('4. What the weights mean for an individual woman', level=1)
para(f"Start with a typical woman from the study: **{ref['age']:.0f} years old, {ref['weight_kg']:.0f} kg, "
     f"{height:.2f} m (BMI {ref['bmi']:.0f}), {ref['years_since_menopause']:.0f} years "
     f"since menopause, never used estrogen, no prior fracture, no steroid use, no family history, "
     f"never smoked, fewer than 3 drinks a day, average income.** The model puts her risk of "
     f"osteopenia or worse at **{pct(base)}**. That is high because {pct(prev)} of the women in the study "
     f"had osteopenia or worse.")
para("**Table 3. How her predicted risk changes when one thing about her changes**", after=3)
r_light, r_heavy = risk(weight_kg=ref['weight_kg'] - 10), risk(weight_kg=ref['weight_kg'] + 10)
r_old = risk(age=ref['age'] + 5)
r_fx = risk(any_prior_fracture=1.0)
r_fam = risk(family_hx_osteoporosis=1.0)
r_ysm = risk(years_since_menopause=ref['years_since_menopause'] + 5)
table(['If she…', 'Predicted risk', 'Change'], [
    ['is as described (starting point)', f'**{pct(base)}**', '—'],
    [f"weighs 10 kg less ({ref['weight_kg'] - 10:.0f} kg)", pct(r_light), pp(r_light)],
    [f"weighs 10 kg more ({ref['weight_kg'] + 10:.0f} kg)", pct(r_heavy), pp(r_heavy)],
    ['has had a prior fracture', pct(r_fx), pp(r_fx)],
    ['has a family history of osteoporosis', pct(r_fam), pp(r_fam)],
    [f"is 5 years older ({ref['age'] + 5:.0f})", pct(r_old), pp(r_old)],
    ['is 5 years further past menopause', pct(r_ysm), pp(r_ysm)],
], [3.6, 1.4, 1.6], key_rows=[0])
para("**Body weight across its usual range** (everything else as above):", after=3)
ws = [55, 65, 75, 85, 95]
table(['Weight'] + [f'{w} kg' for w in ws],
      [['Predicted risk'] + [pct(risk(weight_kg=float(w))) for w in ws]],
      [1.6] + [1.0] * len(ws))
hi = risk(weight_kg=60.0, age=63.0, any_prior_fracture=1.0, family_hx_osteoporosis=1.0)
lo = risk(weight_kg=95.0, age=54.0)
para(f"**Two contrasting women.** A 63-year-old who weighs 60 kg, has had a fracture and has a family "
     f"history of osteoporosis: **{pct(hi)}**. A 54-year-old who weighs 95 kg with neither: **{pct(lo)}**.")
para("Weight moves every woman's prediction, because it varies widely from woman to woman "
     f"(standard deviation {sd_wt:.0f} kg). A prior fracture or a family history changes the risk a lot, "
     f"but only for the women who have them: {pct(pct_fx)} had a prior fracture and {pct(pct_fam)} had a "
     "family history of osteoporosis.",
     after=2)

doc.add_heading('5. How much the predictions depend on each factor', level=1)
para("An odds ratio tells you whether a factor is **associated** with low bone density. A separate "
     "question is how much the model's ability to tell women apart **depends** on it. We measured "
     "that in two ways, both using the **AUC**.")
bullet("**AUC** is the chance that, given one woman with osteopenia or worse and one without, the "
       "model gives the higher risk to the right woman. 0.5 is a coin toss; 1.0 is perfect. The "
       "full model scores about 0.75.")
bullet("**Scramble test:** shuffle one factor's values between women and see how much the AUC "
       "drops. This shows how much the trained model relies on it.")
bullet("**Leave-out test:** rebuild the model without the factor and see how much AUC is lost. "
       "This shows whether the other factors can make up for it.")
para("**Table 4. AUC lost when each factor is scrambled or left out** (largest first)", after=3)
names = {k: v[0] for k, v in labels.items()}
names['alcohol_cat'] = 'Alcohol (both categories)'
perm = clin['dAUC (LR)']
show = ['weight_kg', 'any_prior_fracture', 'age', 'family_hx_osteoporosis', 'bmi',
        'phq9_score', 'years_since_menopause', 'parental_hip_fracture']
rows = []
for f in show:
    d = drop1.loc[f]
    sig = d['p (Holm)'] < 0.05
    rows.append([names[f], f"{perm[f]:.3f}",
                 neg(f"{d['dAUC primary']:+.3f} {d['95% CI'].replace('[', '(').replace(']', ')')}")
                 + (' *' if sig else '')])
others = perm.drop(show).abs().max()
rows.append(['All other factors', f"under {max(others, 0.001):.3f} each", 'about 0.001 or less each'])
table(['Risk factor', 'Scramble test: AUC lost', 'Leave-out test: AUC lost (95% CI)'], rows,
      [2.4, 1.9, 2.4], key_rows=[0])
para("* Statistically significant after correcting for testing 15 factors (Holm correction).",
     size=9.5, color=MUTED, after=2)
para(f"Scrambling weight drops the AUC by {perm['weight_kg']:.2f}, from about 0.75 to near a coin "
     f"toss. No other factor costs more than {perm.drop('weight_kg').max():.2f}. In the leave-out "
     f"test, losses are mostly smaller, because the remaining factors partly make up for the one "
     f"left out. For example, age and years since menopause are correlated (r = {r_age_ysm:.2f}).")

para("**Table 5. Removing whole groups of factors at once**", after=3)
nice = {
    'drop body size (bmi + weight_kg)': 'Remove weight and BMI',
    'drop all menopause/hormone vars': 'Remove years since menopause and estrogen use',
    'drop all lifestyle vars': 'Remove smoking and alcohol',
    'drop all history/family vars': 'Remove prior fracture, steroid use, parental hip fracture and family history',
    'KEEP only age + weight (OST inputs)': 'Keep only age and weight',
    'KEEP only age + bmi': 'Keep only age and BMI',
}
rows = [['All 15 factors (full model)', f"{block['Full panel AUC'].iloc[0]:.3f}", '—']]
for _, r in block.iterrows():
    # The CSV reports full minus reduced; flip the delta and its interval to reduced minus full.
    lo_ci, hi_ci = (float(v) for v in r['95% CI'].strip('[]').split(','))
    rows.append([nice[r['Test']], f"{r['Reduced AUC']:.3f}",
                 neg(f"{-r['Delta AUC']:+.3f} ({-hi_ci:+.3f}, {-lo_ci:+.3f})")])
table(['Model', 'AUC', 'Change vs full model (95% CI)'], rows, [3.3, 1.0, 2.3], key_rows=[0, 1])
para("Note: the change is shown as the reduced model minus the full model, so a negative number "
     "is a loss.", size=9.5, color=MUTED, after=2)
hist = block[block['Test'].str.startswith('drop all history')].iloc[0]
para("**Only removing body size makes a large difference.** Removing the fracture and family-history "
     f"group costs a small but measurable {hist['Delta AUC']:.3f}; removing the menopause or lifestyle "
     "groups costs nothing. Age and weight alone, the two inputs of the Osteoporosis "
     f"Self-Assessment Tool (OST), score {keep2['Reduced AUC']:.3f}, within 0.01 of the full model.")

doc.add_heading("6. Why BMI's odds ratio is misleading", level=1)
keepb = block[block['Test'].str.startswith('KEEP only age + bmi')].iloc[0]
bmi_or, bmi_ci = fmt_or('bmi')
para(f"BMI and body weight are almost the same measurement in this group: they correlate at {r_wt_bmi:.2f}. "
     "When both are in the model, weight takes the credit. What is left for BMI is a small "
     f"correction that comes out as an odds ratio above 1 ({bmi_or}, {bmi_ci}), as if a higher BMI "
     "raised risk. That is a statistical leftover of the two being so closely linked, not a real effect. "
     "Body size is still very important: removing **both** together is what costs the "
     f"model its accuracy (AUC {body['Full panel AUC']:.3f} to {body['Reduced AUC']:.3f}). A model "
     f"built on age and BMI instead of age and weight was weaker ({keepb['Reduced AUC']:.3f} vs "
     f"{keep2['Reduced AUC']:.3f}). So measured weight is the better single input.")

doc.add_heading('7. Osteoporosis (T-score ≤ −2.5)', level=1)
ost = verdict[verdict['Target'].str.startswith('Osteoporosis')].iloc[0]
n_op = int((df['t_score'] <= -2.5).sum())
para(f"The tables above are for osteopenia or worse ({int(y.sum()):,} women). Only {n_op} women had "
     f"osteoporosis. That is about {n_op / 16:.0f} cases per model column, just under the usual minimum "
     f"of 10, so we don't report separate weights for it. The model ranks women "
     f"well for osteoporosis (AUC {ost['Nested AUC']:.3f}, against {ost['Comparator AUC']:.3f} for "
     f"OST, which uses only age and weight): a small but statistically detectable gain.")

doc.add_heading('8. What this means in practice', level=1)
bullet("A clinic can capture most of the model's information with **a scale and a date of birth**. "
       "A prior fracture and a family history of osteoporosis are worth asking about too.")
bullet("Adding the remaining questions (estrogen use, income, steroids, smoking, alcohol, sleep, diabetes) "
       "didn't make the model better at picking out women with low bone density in this data. "
       "Several of them are still recognised risk factors for fracture, which this study didn't "
       "measure.")
bullet("These are associations in a cross-sectional survey of postmenopausal women of all races "
       "aged 50–65. They describe who has low bone density now, not what causes it. Race was not one "
       "of the factors.")

doc.add_heading('Glossary', level=1)
for term, text in [
    ('Odds ratio (OR): ', 'how many times the odds of the outcome change for a one-step change in '
                          'the factor. 1 = no change.'),
    ('Adjusted: ', 'estimated with all other factors held constant.'),
    ('95% confidence interval (CI): ', 'the range the true value is likely to be in. If it '
                                       'includes 1 (for an OR) or 0 (for a change in AUC), there '
                                       'is no reliable effect.'),
    ('AUC: ', 'how well the model separates women with and without the outcome. 0.5 = coin toss, '
              '1.0 = perfect.'),
    ('Holm correction: ', 'an adjustment that guards against chance findings when many factors are '
                          'tested at once.'),
]:
    p = doc.add_paragraph(style='List Bullet')
    p.add_run(term).bold = True
    p.add_run(text)
    p.paragraph_format.space_after = Pt(2)

para("Source: odds ratios, scramble and leave-out results are from the analysis reported in the "
     "manuscript. The worked examples in Sections 3 and 4 were calculated from the same model for "
     "this guide. The predicted risks use the model without class weighting, so they match the "
     "study's observed rates; its odds ratios agree with Table 1 to within 0.05.",
     size=9, color=MUTED, italic=True)

doc.save(OUT)
print('wrote', OUT)
