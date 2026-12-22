"""Build Specialist_Question_Treated_Women.docx comparing three cohort options (all races).

  A  all women (main outputs, outputs/)
  B  exclude the women treated for osteoporosis (outputs/treated_exclusion/option_b)
  C  exclude every woman with a prior diagnosis (outputs/treated_exclusion/option_c)

B and C come from treated_exclusion_analysis.py. Every number is read from the run outputs.
Usage: python extra_reading/build_specialist_question_treated.py [output.docx]
"""
import os
import re
import sys

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Inches

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TX = os.path.join(REPO, 'outputs', 'treated_exclusion')
RUNS = {
    'A': {'out': os.path.join(REPO, 'outputs'), 'log': None},
    'B': {'out': os.path.join(TX, 'option_b'), 'log': os.path.join(TX, 'option_b', 'run_log.txt')},
    'C': {'out': os.path.join(TX, 'option_c'), 'log': os.path.join(TX, 'option_c', 'run_log.txt')},
}
CUTOFF = '0.35'
RACE = {'1': 'Mexican American', 'mexican american': 'Mexican American',
        '2': 'Other Hispanic', 'other hispanic': 'Other Hispanic',
        '3': 'Non-Hispanic White', 'non-hispanic white': 'Non-Hispanic White',
        '4': 'Non-Hispanic Black', 'non-hispanic black': 'Non-Hispanic Black',
        '5': 'Other or multiracial', 'other race - including multi-racial': 'Other or multiracial'}
LABEL = {'A': '(a) Keep all women', 'B': '(b) Exclude treated women',
         'C': '(c) Exclude all diagnosed women'}
N_INPUTS = 16


def load(k):
    o = RUNS[k]['out']
    r = {}
    t1 = pd.read_csv(os.path.join(o, 'table_one.csv'), thousands=',')
    n = t1[t1['Variable'] == 'n'].iloc[0]
    r['n'] = int(str(n['All']).replace(',', ''))
    r['osteoporosis'] = int(str(n['Osteoporosis (T <= -2.5)']).replace(',', ''))
    r['osteopenia_plus'] = int(str(n['Low bone mass (-2.5 < T <= -1.0)']).replace(',', '')) + r['osteoporosis']
    v = pd.read_csv(os.path.join(o, 'nested_cv_verdict.csv'))
    v = v[v['Comparator'].str.startswith('OST')]
    for tgt, key in [('Osteopenia', 'pen'), ('Osteoporosis', 'por')]:
        row = v[v['Target'].str.startswith(tgt)].iloc[0]
        r[f'{key}_auc'] = row['Nested AUC']
        r[f'{key}_ost'] = row['Comparator AUC']
        r[f'{key}_delta'] = row['Delta vs comparator']
        r[f'{key}_ci'] = row['95% CI']
        r[f'{key}_verdict'] = row['Verdict']
    tv = pd.read_csv(os.path.join(o, 'temporal_validation.csv'))
    tv = tv[tv['Model'] == 'Logistic regression, unweighted']
    for tgt, key in [('Osteopenia', 'pen'), ('Osteoporosis', 'por')]:
        row = tv[tv['Target'].str.startswith(tgt)].iloc[0]
        r[f't_{key}_auc'] = row['Test AUC']
        r[f't_{key}_ost'] = row['OST test AUC']
        r[f't_{key}_events'] = int(row['Test events'])
        r[f't_{key}_slope'] = row['Calibration slope']
        r[f't_{key}_pred'] = row['Mean predicted']
        r[f't_{key}_obs'] = row['Observed']
    ts = pd.read_csv(os.path.join(o, 'threshold_sweep.csv'), dtype=str)
    row = ts[ts['Probability Cutoff'] == CUTOFF].iloc[0]
    r['sens40'] = row['Sensitivity']
    r['scans40'] = int(row['DXAs ordered'])
    r['missed40'] = int(row['Missed'])
    cp = pd.read_csv(os.path.join(o, 'clinical_predictor_table.csv')).set_index('Predictor')
    r['or'] = {p: f"{cp.loc[p, 'OR']:.2f} {cp.loc[p, '95% CI']}" +
               ('' if cp.loc[p, 'Direction'] != 'ns' else ', n.s.')
               for p in cp.index}
    if RUNS[k]['log']:
        log = open(RUNS[k]['log'], encoding='utf-8', errors='replace').read()
        m = re.search(r'either \(excluded\)\s+(\d+)', log)
        r['n_excluded'] = int(m.group(1))
        m = re.search(r'excluded women: T<=-1.0 (\d+)\s+T<=-2.5 (\d+)\s+mean T ([+-][\d.]+)', log)
        r['ex_pen'], r['ex_por'], r['ex_meanT'] = int(m.group(1)), int(m.group(2)), m.group(3)
        r['told'] = int(re.search(r'told osteoporosis\s+(\d+)', log).group(1))
        r['treated'] = int(re.search(r'treated / prescribed med\s+(\d+)', log).group(1))
    return r


R = {k: load(k) for k in RUNS}
N = R['A']['n']
assert R['B']['n'] == N - R['B']['n_excluded']
assert R['C']['n'] == N - R['C']['n_excluded']

# Who is excluded, by race group (cohort + OSQ answers; same coding as the analysis script)
sys.path.insert(0, REPO)
from treated_exclusion_analysis import load_osq  # noqa: E402
coh = pd.read_csv(os.path.join(REPO, 'data', 'processed', 'analysis_cohort_postmenopausal.csv'),
                  low_memory=False).merge(load_osq(), on='SEQN', how='left')
coh['race'] = coh['RIDRETH1'].astype(str).str.strip().str.lower().str.replace(r'\.0$', '', regex=True).map(RACE)
assert coh['race'].notna().all()
coh['tx'] = coh['treated_osteoporosis'] == 1
coh['dx'] = (coh['told_osteoporosis'] == 1) | coh['tx']
assert int(coh['tx'].sum()) == R['B']['n_excluded'] and int(coh['dx'].sum()) == R['C']['n_excluded']
mean_T = coh['t_score'].mean()

# ------------------------------------------------------------------ document helpers
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
for side in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'):
    setattr(sec, side, Inches(0.9))
st = doc.styles['Normal']
st.font.name = 'Calibri'
st.font.size = Pt(11)
for name, size in [('Title', 20), ('Heading 1', 14), ('Heading 2', 12)]:
    s = doc.styles[name]
    s.font.name = 'Calibri'
    s.font.size = Pt(size)
    s.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)


def para(text='', bold_lead=None, italic=False, size=None):
    p = doc.add_paragraph()
    if bold_lead:
        p.add_run(bold_lead).bold = True
    run = p.add_run(text)
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(6)
    return p


def bullet(text, bold_lead=None, style='List Bullet'):
    p = doc.add_paragraph(style=style)
    if bold_lead:
        p.add_run(bold_lead).bold = True
    p.add_run(text)
    p.paragraph_format.space_after = Pt(3)
    return p


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_fill)
    tcPr.append(shd)


def table(header, rows, widths=None, note=None):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ''
        c.paragraphs[0].add_run(h).bold = True
        shade(c, 'D9E2F3')
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
    for row in t.rows:
        for i, c in enumerate(row.cells):
            for p in c.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                for run in p.runs:
                    run.font.size = Pt(9.5)
            if widths:
                c.width = Inches(widths[i])
    if note:
        p = para(note, italic=True, size=9)
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def pct(a, b):
    return f"{a:,} ({a / b:.1%})"


A, B, C = R['A'], R['B'], R['C']
W4 = [2.3, 1.45, 1.45, 1.5]
HDR = ['', LABEL['A'], LABEL['B'], LABEL['C']]

# ------------------------------------------------------------------ content
doc.add_heading('Question for the osteoporosis specialist', level=0)
para('Should women already diagnosed with or treated for osteoporosis be excluded from '
     'the screening model?', italic=True)

doc.add_heading('1. Background', level=1)
para("We are developing a model that predicts low bone density without a DXA scan, to help "
     f"decide who should be referred for a first scan. The cohort is {N:,} postmenopausal "
     "women of all races aged 50–65 from NHANES (2005–2020). Outcomes come from the "
     "measured hip DXA T-score (the lower of femoral neck and total hip, NHANES III "
     "reference): osteopenia or worse (T ≤ −1.0) and osteoporosis (T ≤ −2.5). The model uses "
     f"{N_INPUTS} inputs available in primary care, such as weight, age, prior fracture and "
     "family history; race is not an input. Our comparator is the Osteoporosis Self-Assessment "
     "Tool (OST = 0.2 × [weight − age]).")
para("An earlier version of this question used the White-only cohort (1,111 women). This "
     "version repeats every analysis in the all-races cohort.", italic=True, size=10)

doc.add_heading('2. The issue', level=1)
para('NHANES asks every woman "Has a doctor ever told you that you had osteoporosis?" '
     '(OSQ060). Women who answer yes are then asked whether they were treated (OSQ070, '
     '2005–2010) or prescribed medication for it (OSQ072, 2013–2020).')
bullet(f" reported a prior diagnosis ({C['told'] / N:.1%} of the cohort).",
       bold_lead=f"{C['told']} women")
bullet(f" of them also reported treatment or medication ({B['treated'] / N:.1%} of the "
       "cohort).", bold_lead=f"{B['treated']}")
para('Their measured scans:')


def scan_row(label, r, n):
    normal = n - r['ex_pen']
    pen_only = r['ex_pen'] - r['ex_por']
    return [label, n, pct(normal, n), pct(pen_only, n), pct(r['ex_por'], n), r['ex_meanT']]


table(['Group', 'n', 'Normal (T > −1.0)', 'Osteopenia', 'Osteoporosis', 'Mean T-score'],
      [scan_row('All diagnosed women', C, C['n_excluded']),
       scan_row('Treated women only', B, B['n_excluded'])],
      widths=[1.7, 0.5, 1.3, 1.1, 1.1, 1.0],
      note=f"For comparison, the whole cohort of {N:,} had a mean T-score of {mean_T:.2f}.".replace(' -', ' −'))
para('Women diagnosed with osteoporosis whose scan is now normal or only osteopenic may reflect '
     'treatment effects, inaccurate self-report, or a diagnosis made at another site such as '
     'the spine. NHANES does not record the drug, how long it was taken, or whether it is '
     'current.')

para('', bold_lead='By race group:')
race_rows = []
for g in ['Non-Hispanic White', 'Non-Hispanic Black', 'Mexican American', 'Other Hispanic',
          'Other or multiracial']:
    sub = coh[coh['race'] == g]
    race_rows.append([g, f"{len(sub):,}", pct(int(sub['dx'].sum()), len(sub)),
                      pct(int(sub['tx'].sum()), len(sub))])
table(['Group', 'Women', 'Reported a diagnosis', 'Reported treatment'], race_rows,
      widths=[2.0, 0.9, 1.8, 1.8],
      note='Exclusion would remove a larger share of some groups than others, which changes the '
           'race mix of the cohort.')

doc.add_heading('3. What changes under each option', level=1)
para('We re-ran the full analysis three ways. Option (a) is the current main analysis. '
     'Options (b) and (c) are exploratory re-runs; the main code was not changed.', italic=True)

doc.add_heading('3.1 Cohort size', level=2)
table(HDR, [
    ['Women'] + [f"{R[k]['n']:,}" for k in 'ABC'],
    ['Osteopenia or worse', pct(A['osteopenia_plus'], A['n']), pct(B['osteopenia_plus'], B['n']),
     pct(C['osteopenia_plus'], C['n'])],
    ['Osteoporosis', pct(A['osteoporosis'], A['n']), pct(B['osteoporosis'], B['n']),
     pct(C['osteoporosis'], C['n'])],
    ['Osteoporosis cases per model input (recommended ≥ 10)',
     f"{A['osteoporosis'] / N_INPUTS:.2f}", f"{B['osteoporosis'] / N_INPUTS:.2f}",
     f"{C['osteoporosis'] / N_INPUTS:.2f}"],
], widths=W4)

doc.add_heading('3.2 Model performance (nested cross-validation AUC)', level=2)


def perf(key):
    return [['Model AUC'] + [f"{R[k][f'{key}_auc']:.3f}" for k in 'ABC'],
            ['OST AUC'] + [f"{R[k][f'{key}_ost']:.3f}" for k in 'ABC'],
            ['Model minus OST [95% CI]'] +
            [f"{R[k][f'{key}_delta']:+.3f} {R[k][f'{key}_ci']}" for k in 'ABC'],
            ['Verdict'] + [R[k][f'{key}_verdict'] for k in 'ABC']]


para('', bold_lead='Osteopenia or worse')
table(HDR, perf('pen'), widths=W4)
para('', bold_lead='Osteoporosis')
table(HDR, perf('por'), widths=W4,
      note='"Not separable" means the 95% confidence interval for the difference includes zero.')

doc.add_heading('3.3 Later-years test (trained on 2005–2014, tested on 2017–2020)', level=2)
table(HDR, [
    ['Osteopenia AUC (OST)'] + [f"{R[k]['t_pen_auc']:.3f} ({R[k]['t_pen_ost']:.3f})" for k in 'ABC'],
    ['Osteoporosis AUC (OST)'] + [f"{R[k]['t_por_auc']:.3f} ({R[k]['t_por_ost']:.3f}), "
                                  f"{R[k]['t_por_events']} cases" for k in 'ABC'],
    ['Calibration slope, osteopenia (ideal 1.0)'] + [f"{R[k]['t_pen_slope']:.2f}" for k in 'ABC'],
    ['Mean predicted vs observed, osteopenia'] +
    [f"{R[k]['t_pen_pred']:.0%} vs {R[k]['t_pen_obs']:.0%}" for k in 'ABC'],
], widths=W4, note='Plain logistic regression, so the three options are compared on the same model.')

doc.add_heading(f'3.4 Screening rule: scan if predicted risk ≥ {float(CUTOFF):.0%}', level=2)
table(HDR, [
    ['Women with osteopenia or worse found'] + [R[k]['sens40'] for k in 'ABC'],
    ['Scans avoided'] + [f"{R[k]['n'] - R[k]['scans40']} of {R[k]['n']:,} "
                         f"({(R[k]['n'] - R[k]['scans40']) / R[k]['n']:.1%})" for k in 'ABC'],
    ['Cases missed'] + [R[k]['missed40'] for k in 'ABC'],
], widths=W4, note='Calibrated random forest, as in the current manuscript.')

doc.add_heading('3.5 Odds ratios for osteopenia or worse (95% CI)', level=2)
OR_ROWS = [('weight_kg', 'Weight, per 10 kg'), ('any_prior_fracture', 'Prior fracture'),
           ('family_hx_osteoporosis', 'Family history of osteoporosis'),
           ('age', 'Age, per 5 years'), ('years_since_menopause', 'Years since menopause, per 5'),
           ('phq9_score', 'Depression score (PHQ-9), per 5 points'),
           ('ever_used_estrogen', 'Ever used estrogen'),
           ('poverty_income_ratio', 'Income (poverty-income ratio), per unit'),
           ('steroid_use', 'Oral steroid use')]
table(HDR, [[lab] + [R[k]['or'][p] for k in 'ABC'] for p, lab in OR_ROWS], widths=W4,
      note='n.s. = not statistically significant (confidence interval includes 1).')

doc.add_heading('3.6 Summary', level=2)
bullet(f" Osteopenia AUC is {A['pen_auc']} / {B['pen_auc']} / {C['pen_auc']} under options "
       "(a) / (b) / (c).", bold_lead='Osteopenia results barely change.')
bullet(f" {A['por_auc']} / {B['por_auc']} / {C['por_auc']}, but on "
       f"{A['osteoporosis']} / {B['osteoporosis']} / {C['osteoporosis']} cases.",
       bold_lead='Osteoporosis AUC:')
beats = [(k, key) for k in 'ABC' for key in ('pen', 'por')
         if R[k][f'{key}_verdict'] != 'Not separable']
if not beats:
    bullet(" Under every option the difference from OST is not statistically separable.",
           bold_lead='The model does not clearly beat OST.')
else:
    desc = '; '.join(f"option ({k.lower()}), {'osteopenia' if key == 'pen' else 'osteoporosis'}: "
                     f"{R[k][f'{key}_delta']:+.3f} {R[k][f'{key}_ci']}" for k, key in beats)
    bullet(f" The model beats OST in {desc}. Every other comparison is not separable. "
           "The gains are small, and a confidence interval that starts near zero is fragile.",
           bold_lead='Comparison with OST.')
NAMES = {'weight_kg': 'Body weight', 'any_prior_fracture': 'Prior fracture',
         'family_hx_osteoporosis': 'Family history', 'age': 'Age',
         'years_since_menopause': 'Years since menopause', 'phq9_score': 'Depression score',
         'ever_used_estrogen': 'Estrogen use', 'poverty_income_ratio': 'Household income',
         'steroid_use': 'Oral steroid use'}
stable = [NAMES[p] for p, _ in OR_ROWS
          if all('n.s.' not in R[k]['or'][p] for k in 'ABC')]
changed = [p for p, _ in OR_ROWS if len({'n.s.' in R[k]['or'][p] for k in 'ABC'}) > 1]
never = [NAMES[p] for p, _ in OR_ROWS if all('n.s.' in R[k]['or'][p] for k in 'ABC')]
bullet(' Significant under all three options: ' + ', '.join(s.lower() for s in stable) + '.',
       bold_lead='Risk factors:')
for p in changed:
    bullet(" significant under " +
           ', '.join(f'({k.lower()})' for k in 'ABC' if 'n.s.' not in R[k]['or'][p]) +
           "; not significant under " +
           ', '.join(f'({k.lower()})' for k in 'ABC' if 'n.s.' in R[k]['or'][p]) + '.',
           bold_lead=NAMES[p] + ' is')
if never:
    bullet(' ' + ', '.join(never) + '.', bold_lead='Not significant under any option:')

doc.add_heading('4. What published studies did', level=1)
para('We read the methods sections of 13 studies. None excluded women only for a prior '
     'diagnosis. Three excluded women already on treatment.')
doc.add_heading('Excluded women on osteoporosis treatment', level=2)
LIT_EXCL = [
    ('Zheng, Crandall et al., JAMA Network Open, 2025.',
     ' Women’s Health Initiative Bone Density Substudy, women 50–64, OST/ORAI/OSIRIS. Included '
     'only women "who reported at baseline that they were not using prescription osteoporosis '
     'drug therapies (bisphosphonate, calcitonin, or selective estrogen receptor modulator)"; '
     '37 excluded. https://pmc.ncbi.nlm.nih.gov/articles/PMC11920839/'),
    ('Tang et al., Frontiers in Endocrinology, 2026.',
     ' NHANES 2003–2020, women 60+. Excluded "use of corticosteroids such as prednisone or oral '
     'medications for osteoporosis treatment (excluded 437 cases)." '
     'https://www.frontiersin.org/journals/endocrinology/articles/10.3389/fendo.2025.1719698/full'),
    ('Chlapoutakis et al., J Musculoskelet Neuronal Interact, 2024.',
     ' Crete, 258 women aged 50–64. "Patients already under treatment for osteoporosis … were '
     'excluded from the study." https://pmc.ncbi.nlm.nih.gov/articles/PMC11609562/'),
]
for lead, txt in LIT_EXCL:
    bullet(txt, bold_lead=lead, style='List Number')
doc.add_heading('No diagnosis or treatment exclusion', level=2)
LIT_NONE = [
    ('Suh et al., J Med Internet Res, 2023.', ' NHANES + KNHANES. https://www.jmir.org/2023/1/e40179'),
    ('Yoo et al., Yonsei Med J, 2013.', ' KNHANES, SVM vs OST. Authors noted medication effects '
     'were "difficult to consider." https://pmc.ncbi.nlm.nih.gov/articles/PMC3809875/'),
    ('Wang J et al., BMC Musculoskelet Disord, 2026.', ' NHANES nomogram. '
     'https://pmc.ncbi.nlm.nih.gov/articles/PMC13330492/'),
    ('Huang et al., BMC Med Inform Decis Mak, 2025.', ' NHANES, body measurements. '
     'https://pmc.ncbi.nlm.nih.gov/articles/PMC12465568/'),
    ('Zhu et al., Medicine, 2026.', ' NHANES, postmenopausal women with CKD. '
     'https://pmc.ncbi.nlm.nih.gov/articles/PMC13008175/'),
    ('Huang WC et al., Bone Reports, 2025.', ' Taiwan, ANN vs OSTA. '
     'https://pmc.ncbi.nlm.nih.gov/articles/PMC11783436/'),
    ('Ou Yang et al., Int J Environ Res Public Health, 2021.', ' Taiwan, ML vs OSTA. '
     'https://pmc.ncbi.nlm.nih.gov/articles/PMC8305021/'),
]
for lead, txt in LIT_NONE:
    bullet(txt, bold_lead=lead, style='List Number')
doc.add_heading('Used the diagnosis as an input or outcome', level=2)
LIT_USED = [
    ('Xu et al., Frontiers in Public Health, 2024.', ' NHANES. Prior osteoporosis diagnosis was a '
     'predictor, and self-report counted toward the outcome. '
     'https://www.frontiersin.org/journals/public-health/articles/10.3389/fpubh.2024.1347219/full'),
    ('Wu et al., Preventive Medicine Reports, 2023.', ' NHANES postmenopausal women. The outcome '
     'was self-reported diagnosis alone. https://pmc.ncbi.nlm.nih.gov/articles/PMC10472296/'),
]
for lead, txt in LIT_USED:
    bullet(txt, bold_lead=lead, style='List Number')
doc.add_heading('Unclear', level=2)
bullet(' Louisiana Osteoporosis Study. Exclusions are in a supplement we did not review. '
       'https://pmc.ncbi.nlm.nih.gov/articles/PMC11196804/',
       bold_lead='Qiu et al., Frontiers in Artificial Intelligence, 2024.', style='List Number')

doc.add_heading('5. Our proposal and questions', level=1)
para(f"We propose option (b): exclude the {B['n_excluded']} women treated for osteoporosis from "
     "the main analysis, following the WHI study (Zheng, Crandall et al. 2025), and report the "
     "full cohort, option (a), as a sensitivity analysis.")
untreated = C['n_excluded'] - B['n_excluded']
QS = [
    (f"Do you agree with excluding the {B['n_excluded']} treated women from the main analysis?",
     ''),
    (f"Should the other {untreated} women who reported a diagnosis but no treatment stay in? ",
     f"Removing them as well, option (c), leaves only {C['osteoporosis']} osteoporosis cases."),
]
for i, (lead, txt) in enumerate(QS, 1):
    para(txt, bold_lead=f'{i}. ' + lead)

doc.add_heading('Notes', level=1)
bullet('Diagnosis and treatment are self-reported yes/no answers. NHANES does not record the '
       'drug, duration, or whether treatment is current.')
bullet('Options (b) and (c) are exploratory. The main analysis, option (a), is unchanged.')
bullet('Leslie et al. 2013 and the original OST paper (Koh et al. 2001) could not be reviewed, '
       'so they are not listed above.')

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'Specialist_Question_Treated_Women.docx')
doc.save(out)
print('wrote', out)
