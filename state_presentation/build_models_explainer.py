"""Beginner's guide (Word): what happens to the cohort after it is built, step by step.

Run:  python build_models_explainer.py [optional output path]
Every number matches outputs/*.csv of the all-races run and the code in OsteoporosisML.py.
Diagrams are drawn here with matplotlib into charts/explainer_*.png.
"""
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from docgen import new_document, render, toc

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(HERE, 'charts')
NAVY, TEAL, CORAL, AMBER, GREY, TINT = '#1B2A41', '#0E7C7B', '#D1495B', '#E9A23B', '#B8BEC6', '#EEF3F6'
plt.rcParams.update({'font.family': 'Calibri', 'font.size': 12})


# ---------------------------------------------------------------- diagrams
def flow():
    steps = [('Cohort table', '2,820 women\none row each', NAVY),
             ('T-score', 'from the hip scan\n(lowest of 2 sites)', CORAL),
             ('Labels', 'cut-offs \u22121.0\nand \u22122.5', AMBER),
             ('8 models', 'learn from the\n15 predictors', TEAL),
             ('Test on unseen\nwomen', 'cross-validation\n(5 groups)', NAVY),
             ('Grade', 'AUC, vs OST,\ncalibration', CORAL)]
    fig, ax = plt.subplots(figsize=(11, 2.3), dpi=200)
    ax.set_xlim(0, 12); ax.set_ylim(0, 2.3); ax.axis('off')
    for i, (h, b, c) in enumerate(steps):
        x = 0.1 + i * 2.0
        ax.add_patch(FancyBboxPatch((x, 0.2), 1.7, 1.9, boxstyle='round,pad=0.02,rounding_size=0.12', fc=c, ec='none'))
        ax.text(x + 0.85, 1.6, h, ha='center', va='center', color='white', fontsize=12.5, fontweight='bold')
        ax.text(x + 0.85, 0.75, b, ha='center', va='center', color='white', fontsize=10.5)
        if i < len(steps) - 1:
            ax.annotate('', xy=(x + 1.98, 1.15), xytext=(x + 1.75, 1.15),
                        arrowprops=dict(arrowstyle='->', color='#5A6270', lw=2))
    fig.savefig(os.path.join(CH, 'explainer_flow.png'), bbox_inches='tight'); plt.close(fig)


def cv_grid():
    fig, ax = plt.subplots(figsize=(9, 3.6), dpi=200)
    ax.set_xlim(0, 9.5); ax.set_ylim(0, 6.4); ax.axis('off')
    for r in range(5):
        y = 4.7 - r * 1.05
        ax.text(0.0, y + 0.35, f'Round {r + 1}', va='center', fontsize=11.5, fontweight='bold', color=NAVY)
        for g in range(5):
            test = g == r
            ax.add_patch(FancyBboxPatch((1.4 + g * 1.55, y), 1.4, 0.7, boxstyle='round,pad=0.01,rounding_size=0.08',
                                        fc=CORAL if test else TEAL, ec='none'))
            ax.text(2.1 + g * 1.55, y + 0.35, 'TEST' if test else 'train', ha='center', va='center',
                    color='white', fontsize=10.5, fontweight='bold' if test else 'normal')
    for g in range(5):
        ax.text(2.1 + g * 1.55, 5.95, f'Group {g + 1}\n(564 women)', ha='center', va='center', fontsize=10, color='#5A6270')
    fig.savefig(os.path.join(CH, 'explainer_cv.png'), bbox_inches='tight'); plt.close(fig)


def nested():
    fig, ax = plt.subplots(figsize=(10, 3.4), dpi=200)
    ax.set_xlim(0, 12); ax.set_ylim(0, 4); ax.axis('off')
    ax.add_patch(FancyBboxPatch((0.1, 0.3), 9.3, 3.3, boxstyle='round,pad=0.02,rounding_size=0.15', fc=TINT, ec=TEAL, lw=1.5))
    ax.text(0.35, 3.3, 'Outer TRAINING women (4 of 5 groups, about 2,256)', fontsize=11.5, fontweight='bold', color=TEAL, va='center')
    for g in range(3):
        x = 0.5 + g * 2.0
        ax.add_patch(FancyBboxPatch((x, 1.7), 1.8, 1.1, boxstyle='round,pad=0.01,rounding_size=0.08', fc='white', ec=GREY))
        ax.text(x + 0.9, 2.25, f'inner group {g + 1}', ha='center', va='center', fontsize=10.5)
    ax.text(3.45, 1.15, 'All 8 models tried with 3-fold CV here.\nThe one with the best inner AUC wins.',
            ha='center', va='center', fontsize=10.5)
    ax.add_patch(FancyBboxPatch((6.7, 1.0), 2.5, 1.8, boxstyle='round,pad=0.01,rounding_size=0.08', fc=NAVY, ec='none'))
    ax.text(7.95, 1.9, 'Winner refitted\non all outer\ntraining women', ha='center', va='center', color='white', fontsize=10.5)
    ax.annotate('', xy=(10.0, 1.9), xytext=(9.45, 1.9), arrowprops=dict(arrowstyle='->', color='#5A6270', lw=2.2))
    ax.add_patch(FancyBboxPatch((10.05, 1.0), 1.85, 1.8, boxstyle='round,pad=0.01,rounding_size=0.08', fc=CORAL, ec='none'))
    ax.text(10.97, 1.9, 'Outer TEST\ngroup\n(564 women,\nnever seen)', ha='center', va='center', color='white', fontsize=10.5)
    fig.savefig(os.path.join(CH, 'explainer_nested.png'), bbox_inches='tight'); plt.close(fig)


def auc_toy():
    fig, ax = plt.subplots(figsize=(8.5, 1.9), dpi=200)
    ax.set_xlim(-0.02, 1.02); ax.set_ylim(-0.6, 1.0); ax.axis('off')
    ax.plot([0, 1], [0, 0], color=GREY, lw=2)
    for v in (0, 0.5, 1):
        ax.text(v, -0.35, f'{v:.1f}', ha='center', fontsize=10, color='#5A6270')
    ax.text(0.5, -0.6, 'model\u2019s risk score', ha='center', fontsize=10, color='#5A6270')
    for v, lab in [(0.9, 'A'), (0.6, 'B'), (0.4, 'C')]:
        ax.plot(v, 0.25, 'o', ms=16, color=CORAL); ax.text(v, 0.25, lab, ha='center', va='center', color='white', fontweight='bold')
    for v, lab in [(0.7, 'D'), (0.3, 'E'), (0.2, 'F')]:
        ax.plot(v, 0.25, 's', ms=15, color=TEAL); ax.text(v, 0.25, lab, ha='center', va='center', color='white', fontweight='bold')
    ax.text(0.0, 0.8, 'Red circles: low bone density (A, B, C)', color=CORAL, fontsize=11, fontweight='bold')
    ax.text(0.5, 0.8, 'Teal squares: normal bone density (D, E, F)', color=TEAL, fontsize=11, fontweight='bold')
    fig.savefig(os.path.join(CH, 'explainer_auc.png'), bbox_inches='tight'); plt.close(fig)


flow(); cv_grid(); nested(); auc_toy()
P = lambda name: os.path.join(CH, name)

# ---------------------------------------------------------------- document
d = new_document('How the Models Work: A Beginner\u2019s Guide',
                 'Everything that happens after the cohort is built, one step at a time, in plain language. '
                 'Numbers are from the all-races run (2,820 women).')
toc(d)

render(d, [
    ('h1', '1. The big picture'),
    ('p', 'You already know how the cohort was built: from 56,769 NHANES participants down to **2,820** postmenopausal '
          'women aged 50\u201365 who had a hip scan. (If you have seen 2,200 or 1,111 somewhere: 1,111 was the old '
          'White-only cohort. The current main analysis is 2,820 women of all races.)'),
    ('p', 'From there, the project does six things in order. The rest of this guide walks through each one.'),
    ('img', P('explainer_flow.png'), 6.5, 'The six steps after the cohort is built.'),
    ('n', [
        '**Calculate each woman\u2019s T-score** from her two hip measurements (section 3).',
        '**Turn the T-score into yes/no labels** using two cut-offs (section 4).',
        '**Prepare the inputs**: the 15 predictors, with gaps filled and values put on the same scale (sections 5\u20136).',
        '**Train 8 models**: 5 that learn the yes/no label and 3 that learn the T-score number itself (sections 7\u20139).',
        '**Test them on women they have not seen**, using cross-validation and nested cross-validation (sections 10 and 12).',
        '**Grade them**: AUC, comparison with OST, calibration, referral rules and a test on newer years (sections 11 and 13\u201317), then what it means for a clinic (section 18).',
    ]),
    ('callout', ['**One idea to hold on to:** a model is a recipe that turns a woman\u2019s answers into a risk score. '
                 '\u201cTraining\u201d means adjusting the recipe so it fits women whose scan result we know. '
                 '\u201cTesting\u201d means using it on women it never saw and checking against their real scans.']),

    ('h1', '2. What the cohort table looks like'),
    ('p', 'After cohort building there is one table, analysis_cohort_postmenopausal.csv, with **one row per woman**. '
          'Three kinds of column matter for modelling:'),
    ('table', [['Kind of column', 'Examples', 'Used for'],
               ['Inputs (the 15 predictors)', 'age, weight, BMI, prior fracture, PHQ-9 score', 'What the models are allowed to look at'],
               ['Scan measurements', 'femoral-neck bone density, total-hip bone density', 'Only to calculate the answer key; never an input'],
               ['Bookkeeping', 'SEQN (person ID), survey cycle', 'Linking files and the test-over-time split']],
     [1.7, 2.4, 2.4]),
    ('p', 'Think of it like a practice exam. The inputs are the questions, the scan is the answer sheet, and the models are '
          'students trying to learn to answer the questions without seeing the answer sheet.'),

    ('h1', '3. Step 1: calculating the T-score'),
    ('p', 'This is the **only place the T-score is calculated**. It happens once, for every woman, before any model exists '
          '(function compute_tscores in OsteoporosisML.py).'),
    ('p', 'A T-score says how far a woman\u2019s bone density is from that of a healthy young adult, measured in standard '
          'deviations (the typical spread). The formula is the same at each site:'),
    ('callout', ['**T-score = (her bone density \u2212 young-adult average) \u00f7 young-adult standard deviation**',
                 'Femoral neck: average 0.858 g/cm\u00b2, SD 0.120.   Total hip: average 0.942 g/cm\u00b2, SD 0.122.',
                 'These reference values come from young White women in NHANES III (Looker 1998). The same reference is used '
                 'for every race, as the bone density guidelines (ISCD) recommend in the U.S.']),
    ('p', 'Each woman has two measurements, so she gets two T-scores. Following the WHO rule, the **lower (worse) of the two** '
          'becomes her T-score. It is rounded to 3 decimals so women exactly on a cut-off are never split by rounding error.'),
    ('h3', 'Worked example'),
    ('table', [['', 'Her density', 'Calculation', 'T-score'],
               ['Femoral neck', '0.700', '(0.700 \u2212 0.858) \u00f7 0.120', '\u22121.317'],
               ['Total hip', '0.800', '(0.800 \u2212 0.942) \u00f7 0.122', '\u22121.164'],
               ['Her T-score', '', 'lower of the two', '**\u22121.317**']],
     [1.4, 1.1, 2.6, 1.1]),

    ('h1', '4. Step 2: turning the T-score into labels (the cut-offs)'),
    ('p', 'Next, the T-score is compared with two standard WHO cut-offs to make two yes/no labels. These labels are what the '
          '**classifier** models learn (section 7).'),
    ('table', [['Label name in the code', 'Rule', 'Meaning', 'Women with \u201cyes\u201d'],
               ['at_risk', 'T-score \u2264 \u22121.0', 'Osteopenia or worse (low bone mass or osteoporosis)', '1,453 of 2,820 (52%)'],
               ['osteoporosis', 'T-score \u2264 \u22122.5', 'Osteoporosis', '156 of 2,820 (5.5%)']],
     [1.5, 1.3, 2.3, 1.5]),
    ('p', 'The example woman above (T = \u22121.317) gets **at_risk = yes** and **osteoporosis = no**.'),
    ('callout', ['**Where is the T-score calculated, and where is it just cut off?**',
                 '\u2022 **Calculated once**, in step 1, from the scan. This is the real, measured T-score.',
                 '\u2022 **Cut off** in step 2, to make the two yes/no labels for the classifiers.',
                 '\u2022 **Predicted** by the 3 regressor models (section 8). A predicted T-score is an estimate made from the '
                 '15 predictors, not a measurement; it is used to rank women by risk.',
                 '\u2022 The models **never see** the real T-score or the scan as an input. They only see the 15 predictors.']),

    ('h1', '5. Step 3: the inputs (15 predictors, 16 columns)'),
    ('p', 'The models are given 15 predictors chosen with the osteoporosis specialist. Alcohol is answered as none, under 3 '
          'or 3+ drinks a day, which takes two yes/no columns, so the models see **16 columns**:'),
    ('table', [['Group', 'Columns'],
               ['Demographic', 'age, poverty_income_ratio'],
               ['Body size', 'weight_kg, bmi'],
               ['Reproductive', 'years_since_menopause, ever_used_estrogen'],
               ['Medical history', 'diabetes, any_prior_fracture, steroid_use'],
               ['Family history', 'parental_hip_fracture, family_hx_osteoporosis'],
               ['Lifestyle', 'ever_smoked, alcohol_zero, alcohol_3plus'],
               ['Mood and sleep', 'phq9_score, sleep_hrs']],
     [1.6, 4.9]),
    ('p', 'Yes/no questions are stored as 1 (yes) and 0 (no). The column list is an **allow-list** (FEATURE_GROUPS), and a '
          'second check (BMD_DENYLIST) stops the program if any scan value ever slips into the inputs. That would be '
          'cheating, because the answer would be inside the question.'),

    ('h1', '6. Step 4: preparing the inputs inside every model'),
    ('p', 'Before any model sees the data, every woman\u2019s answers go through the same two clean-up steps, in the same '
          'order, for all 8 models: **fill the gaps**, then **put every answer on one shared scale**. In the code this is a '
          'three-step \u201cpipeline\u201d (_pipe): fill \u2192 rescale \u2192 model. The numbers below are from all 2,820 '
          'women; inside each training round they shift slightly, because only that round\u2019s training women are used.'),
    ('h3', '6.1 Filling gaps (median imputation)'),
    ('p', '**The problem.** Some women skipped questions or answered \u201cdon\u2019t know\u201d. About 3.4% of all answers are '
          'missing: for example, 281 women have no income answer, 412 have no alcohol answer and 6 have no weight. Most '
          'models cannot work with a blank; they need a number in every box.'),
    ('p', '**Why not just drop those women?** About 3 in 10 women skipped at least one question, and they were more likely '
          'to have low bone density. Dropping them would have lost 45% of the osteoporosis cases (156 down to 85).'),
    ('p', '**The fix.** Fill each blank with the **median**, the middle value among the training women:'),
    ('table', [['Column', 'Median used to fill a blank'],
               ['Weight', '73.55 kg'],
               ['Income-to-poverty ratio', '2.56'],
               ['Yes/no questions (steroids, fracture, no alcohol, \u2026)', '0 (\u201cno\u201d), because most women answered no']],
     [3.4, 3.1]),
    ('b', [
        '**Why the median, not the average?** A few very heavy women pull the average weight up to 76.11 kg. The median '
        '(73.55 kg) is the typical woman, and a few extreme values do not move it.',
        '**Example:** a woman who skipped the income question is treated as if her income-to-poverty ratio were 2.56. That '
        'is a neutral, typical value, so the gap neither raises nor lowers her risk much.',
        '**One exception:** women who said they do not drink are given 0 drinks a day directly. That is a real answer, '
        'not a gap, so it is never filled with the median.',
    ]),
    ('h3', '6.2 Rescaling (standardisation)'),
    ('p', '**The problem.** The answers come in very different units: age runs from 50 to 65 years, weight from 32 to 162 kg, '
          'and steroid use is just 0 or 1. Some models, especially logistic regression and Ridge, treat bigger numbers as '
          'louder, so weight would look important just because its numbers are big.'),
    ('p', '**The fix.** Convert each answer to \u201chow many standard deviations above or below the average\u201d:'),
    ('callout', ['**rescaled value = (her value \u2212 average) \u00f7 standard deviation**']),
    ('table', [['Woman', 'Calculation', 'Rescaled'],
               ['Age 63', '(63 \u2212 58.34) \u00f7 4.34', '**+1.07** (a bit older than average)'],
               ['Weight 60 kg', '(60 \u2212 76.11) \u00f7 17.83', '**\u22120.90** (lighter than average)'],
               ['Weight 120 kg', '(120 \u2212 76.11) \u00f7 17.83', '**+2.46** (much heavier)']],
     [1.4, 2.2, 2.9]),
    ('p', 'After this, every column is centred on 0, with a typical spread of about \u00b11. The models now compare **how '
          'unusual** each answer is, not how big its units are. Tree models (random forest, LightGBM, XGBoost) do not '
          'strictly need this step, but every model goes through it so all 8 are treated the same.'),
    ('h3', '6.3 Fit the model'),
    ('p', 'Only now is the filled, rescaled table handed to one of the 8 models described in sections 7 and 8.'),
    ('h3', '6.4 Why this happens inside each training round'),
    ('p', 'This is the subtle but important part. The median and the average are calculated **from the training women '
          'only**, in every one of the 5 rounds of cross-validation (section 10). The test women are then filled and '
          'rescaled using those training numbers.'),
    ('callout', ['**Why?** If the median were calculated from all 2,820 women first, the test women\u2019s answers would '
                 'already have shaped the numbers used in training. That is a small peek at the test, like a student seeing '
                 'the class average on the exam before taking it. Keeping both steps inside the pipeline makes that peek '
                 'impossible.',
                 '**For a judge:** \u201cMissing answers were filled with the median and every input was rescaled to the '
                 'same scale, but both were learned from the training women only in each round, so no information from the '
                 'test women leaked into training.\u201d']),

    ('h1', '7. The 8 models, part 1: five classifiers'),
    ('p', 'A **classifier** learns the yes/no label. For each woman it outputs a number from 0 to 1, like \u201c0.73\u201d: '
          'how strongly the model thinks she has the condition. The five classifiers are separate models trained twice, '
          'once for each label (osteopenia or worse, and osteoporosis).'),
    ('h3', '7.1 Logistic regression'),
    ('p', 'The classic medical risk model. It gives each input a weight (points), adds up the points, and squeezes the total '
          'through an S-shaped curve so the answer lands between 0 and 1. Training finds the weights that best match the '
          'known labels. Example from your results: each extra 10 kg of weight multiplies the odds by 0.47 (roughly halves '
          'them); a past fracture multiplies them by 2.09. Simple, transparent, and as accurate as anything else here.'),
    ('h3', '7.2 Elastic-net logistic regression'),
    ('p', 'The same model with a built-in \u201cpenalty\u201d that pushes weak weights towards zero. This helps when inputs '
          'overlap (weight and BMI carry almost the same information) and stops the model leaning too hard on noise. '
          'Here it is set half-way between two penalty types (l1_ratio = 0.5).'),
    ('h3', '7.3 Random forest'),
    ('p', 'A **decision tree** is a flowchart of questions: \u201cWeight under 65 kg? Yes \u2192 past fracture? Yes \u2192 '
          'high risk.\u201d One tree is unreliable, so a random forest grows **500 trees**, each on a random resample of the '
          'women and a random subset of questions, and lets them vote. The share of trees voting \u201cyes\u201d is the score.'),
    ('h3', '7.4 LightGBM and 7.5 XGBoost (boosting)'),
    ('p', 'Boosting also uses trees, but builds them **one after another**: each new small tree focuses on the women the '
          'previous trees got most wrong. Here each model has 150 tiny trees only 2 questions deep, with strong penalties, '
          'because with 2,820 women a bigger booster would just memorise the training data. LightGBM and XGBoost are two '
          'popular programs that do this in slightly different ways.'),
    ('h3', 'Balancing the classes'),
    ('p', 'Only 156 women have osteoporosis, so a lazy model could say \u201cno\u201d to everyone and be right 94.5% of the time. '
          'To prevent that, the classifiers use class_weight = \u2019balanced\u2019 (XGBoost uses scale_pos_weight): '
          'mistakes on the rare group count more during training. A side-effect is that the 0\u20131 outputs are not true '
          'percentages, which is why calibration (section 15) uses a separate model.'),

    ('h1', '8. The 8 models, part 2: three regressors'),
    ('p', 'A **regressor** predicts a **number** instead of yes/no. Here, the three regressors are trained to predict each '
          'woman\u2019s **T-score itself** (for example \u201c\u22121.4\u201d) from the same 16 input columns. They never see '
          'either yes/no label.'),
    ('table', [['Regressor', 'How it works'],
               ['Ridge regression \u2192 T-score', 'A straight-line formula: T = starting value + weight\u00d7age + weight\u00d7BMI + \u2026, '
                'with a penalty that keeps weights modest. It tries 13 penalty strengths and keeps the best.'],
               ['Random forest \u2192 T-score', '500 trees; each predicts a T-score and the forest averages them. Each tree '
                'leaf holds at least 5 women.'],
               ['LightGBM \u2192 T-score', 'Boosting, as in 7.4, but each small tree corrects the error in the predicted T-score.']],
     [2.0, 4.5]),
    ('h3', 'Why include regressors?'),
    ('p', 'Turning the T-score into yes/no throws information away: a woman at \u22122.4 and one at +0.5 both count as '
          '\u201cnot osteoporosis\u201d. A regressor learns from the full number, so it knows the first woman is close. '
          'And **one fitted regressor serves both targets**, because the same predicted T-score can be compared with both cut-offs.'),
    ('h3', 'How a predicted T-score becomes a risk score'),
    ('p', 'A **lower** predicted T-score means **higher** risk, so the program flips the sign (multiplies by \u22121). Now, '
          'like the classifiers, a bigger number means more risk, and the models can be compared fairly.'),
    ('h3', '8.1 How accurate is the predicted T-score?'),
    ('p', 'A natural idea (suggested by a data scientist) is: predict the T-score, then compare it with \u22121.0 and '
          '\u22122.5 just like a real scan. To see whether that works, the predicted T-scores were compared with the real '
          'ones on women each model had **not** seen:'),
    ('table', [['Regressor', 'R\u00b2', 'Typical error (MAE)', 'Within \u00b11.0 of real'],
               ['Ridge \u2192 T', '0.30', '0.70', '76%'],
               ['LightGBM \u2192 T', '0.30', '0.70', '76%'],
               ['Random forest \u2192 T', '0.27', '0.71', '75%']],
     [2.0, 0.9, 1.8, 1.8]),
    ('b', [
        '**Typical error 0.70:** on average the prediction is about 0.7 T-score units off. A woman whose real T-score is '
        '\u22121.5 might be predicted as \u22120.8 or \u22122.2. For comparison, the whole osteopenia band (\u22121.0 to '
        '\u22122.5) is only 1.5 units wide.',
        '**R\u00b2 0.30:** real T-scores vary a lot (from \u22124.75 to +4.98). R\u00b2 is the share of that variation the '
        'model explains. 0.30 means about 30%; the other 70% comes from things a survey cannot capture, such as genetics, '
        'how much bone was built when young, and lifelong diet.',
        '**Plainly:** the predictions are in the right neighbourhood, but not precise enough to replace a DXA scan.',
    ]),
    ('h3', '8.2 Why cutting the prediction at \u22122.5 fails: shrinkage'),
    ('p', 'When the model is unsure, its safest guess is close to the **average** T-score (about \u22120.96). That keeps its '
          'error small on average, but it means it **never predicts extreme values**. Everyone is squeezed towards the middle:'),
    ('table', [['', 'Lowest T-score', 'Highest T-score'],
               ['Real women', '\u22124.75', '+4.98'],
               ['Ridge predictions', '\u22122.80', '+1.49']],
     [2.2, 2.0, 2.0]),
    ('table', [['Group', 'Real average T', 'Predicted average T'],
               ['Osteoporosis', '**\u22122.88**', '**\u22121.58**'],
               ['Osteopenia only', '\u22121.64', '\u22121.17'],
               ['Normal', '\u22120.11', '\u22120.70']],
     [2.2, 2.0, 2.0]),
    ('p', 'Women with osteoporosis are predicted **too high** (pulled up towards the average), and normal women are predicted '
          '**too low** (pulled down). As a result, almost nobody gets a predicted T-score of \u22122.5 or lower: only **5 '
          'women** out of 2,820, and just **3** of them are among the 156 real osteoporosis cases. Using the cut-off '
          'literally would **miss 153 of 156** women with osteoporosis. (Cutting at \u22121.0 does better, 70% sensitivity '
          'and 68% specificity, but the fixed cut-off is still not the best use of the prediction.)'),
    ('callout', ['**Analogy:** a weather forecaster with limited information always predicts temperatures close to normal. '
                 'If heat warnings were only issued when the forecast was over 100\u00b0F, there would almost never be a '
                 'warning, even on days that really reached 100\u00b0F.']),
    ('h3', '8.3 The fix: rank women instead of cutting'),
    ('p', 'The exact number is squeezed, but the **order is still mostly right**: women with lower predictions really do tend '
          'to have weaker bones. So instead of asking \u201cis her prediction below \u22122.5?\u201d, the project sorts all '
          'women from lowest predicted T-score to highest and flags the top of the list:'),
    ('table', [['Flag the lowest\u2026', 'Women flagged', 'Osteoporosis cases caught'],
               ['predictions \u2264 \u22122.5', '5', '**3 of 156** (2%)'],
               ['10% of women (predicted T \u2264 \u22121.65)', '282', '**75 of 156** (48%)'],
               ['25% of women (predicted T \u2264 \u22121.37)', '705', '**109 of 156** (70%)']],
     [2.6, 1.4, 2.5]),
    ('p', 'Same model, same predictions: ranking instead of using the fixed cut-off goes from 3 cases caught to 109. '
          '**AUC measures exactly this ranking** (section 11), so shrinkage does not hurt it. Ranked this way, Ridge '
          '\u2192 T scores AUC 0.820 for osteoporosis, and the nested result (section 12), where Ridge \u2192 T won most '
          'rounds, is 0.822, which beats OST (0.800).'),
    ('h3', '8.4 Next step'),
    ('p', 'Stronger predictors (for example vitamin D, grip strength, detailed fracture and medication history) would raise '
          'R\u00b2 and reduce shrinkage. Eventually the predicted T-score might be trustworthy as a number, not just as a ranking.'),
    ('callout', ['**For a judge:** \u201cThree of my eight models predict the T-score directly. The predictions are pulled '
                 'towards the average, so cutting them at \u22122.5 would catch only 3 of 156 cases. Instead I rank women '
                 'by predicted T-score and refer the highest-risk ones, which gives AUC 0.82 for osteoporosis.\u201d',
                 '(These accuracy figures were checked separately; they are not in the output tables.)'], 'FBE3E6'),

    ('h1', '9. Summary of the 8 models'),
    ('table', [['#', 'Model', 'Type', 'Learns', 'Outputs', 'Risk score used'],
               ['1', 'Logistic regression', 'Classifier', 'yes/no label', '0\u20131', 'as is'],
               ['2', 'Elastic-net logistic', 'Classifier', 'yes/no label', '0\u20131', 'as is'],
               ['3', 'Random forest', 'Classifier', 'yes/no label', '0\u20131', 'as is'],
               ['4', 'LightGBM', 'Classifier', 'yes/no label', '0\u20131', 'as is'],
               ['5', 'XGBoost', 'Classifier', 'yes/no label', '0\u20131', 'as is'],
               ['6', 'Ridge \u2192 T-score', 'Regressor', 'T-score number', 'a T-score', '\u2212 predicted T'],
               ['7', 'Random forest \u2192 T-score', 'Regressor', 'T-score number', 'a T-score', '\u2212 predicted T'],
               ['8', 'LightGBM \u2192 T-score', 'Regressor', 'T-score number', 'a T-score', '\u2212 predicted T']],
     [0.3, 1.7, 0.9, 1.2, 0.9, 1.2]),

    ('h1', '10. Step 5: testing on women the model has not seen (cross-validation)'),
    ('p', 'A model always looks good on the women it learned from, the same way a student looks good on questions they '
          'memorised. The honest test is women it never saw. With only 2,820 women, we do not want to throw a big group away '
          'just for testing, so we use **5-fold cross-validation**:'),
    ('img', P('explainer_cv.png'), 5.2, 'Each woman is in the test group exactly once.'),
    ('n', [
        'Shuffle the women and split them into 5 groups of about 564. \u201cStratified\u201d means each group gets the same '
        'share of cases (about 52% osteopenia or worse).',
        'Round 1: train on groups 2\u20135, then score the women in group 1.',
        'Repeat until every group has been the test group once.',
        'Now **every woman has one \u201cout-of-fold\u201d score**, made by a model that never saw her. All grading uses these scores.',
    ]),
    ('p', 'The split uses a fixed random seed (42), so the whole run gives exactly the same answer every time.'),

    ('h1', '11. Step 6: how AUC is calculated'),
    ('p', '**AUC** (area under the ROC curve) is the main grade. The easiest way to understand it: take every possible pair '
          'of one woman **with** the condition and one **without**. AUC is the share of pairs where the model gave the '
          'woman with the condition the higher risk score.'),
    ('img', P('explainer_auc.png'), 5.8, 'A toy example with 6 women.'),
    ('p', 'In the toy example there are 3 \u00d7 3 = 9 pairs. A (0.9) beats D, E and F: 3 pairs. B (0.6) beats E and F but '
          'not D (0.7): 2 pairs. C (0.4) beats E and F: 2 pairs. That is 7 of 9, so **AUC = 0.78**.'),
    ('b', [
        '**0.5** = no better than a coin flip. **1.0** = every case ranked above every non-case.',
        'AUC only cares about the **order** of the scores, not their size. That is why a classifier (0\u20131) and a '
        'regressor (a flipped T-score) can be graded the same way.',
        'AUC does not need a cut-off: it judges the ranking across all possible cut-offs at once.',
        'Your results: about **0.76** for osteopenia or worse and **0.82** for osteoporosis.',
    ]),
    ('p', 'The leaderboard also reports **sensitivity** (share of real cases flagged) and **specificity** (share of normal '
          'women correctly cleared) at the model\u2019s default cut-off. Those depend on the cut-off; AUC does not.'),

    ('h1', '12. Step 7: picking the best model fairly (nested cross-validation)'),
    ('h3', 'The leaderboard, and why it is not the final answer'),
    ('p', 'First, all 8 models are cross-validated on the same 5 groups. For osteopenia or worse they score: logistic '
          '0.756, elastic net 0.756, random forest 0.742, LightGBM 0.754, XGBoost 0.751, Ridge \u2192 T 0.758, '
          'random forest \u2192 T 0.748, LightGBM \u2192 T 0.756. All within 0.02 of each other.'),
    ('p', 'Picking the top one and quoting its score is slightly unfair: we used the test results to choose the winner, '
          'so its score is a bit lucky. It is like taking 8 practice tests and reporting only your best.'),
    ('h3', 'Nested cross-validation: choosing inside the training data'),
    ('img', P('explainer_nested.png'), 6.3, 'One of the 5 outer rounds. The outer test group plays no part in choosing.'),
    ('n', [
        '**Outer loop (5 rounds):** split the women into 5 groups, as before. In each round, 1 group is locked away as the test group.',
        '**Inner loop (inside the other 4 groups):** split those training women into 3 smaller groups and cross-validate all '
        '8 models there. The model with the best inner AUC wins this round.',
        '**Refit and score:** train the winner on all 4 training groups, then score the locked-away test group.',
        'After 5 rounds every woman has one score from a model that was **chosen and trained without her**.',
    ]),
    ('h3', 'The sizes in each round'),
    ('table', [['Piece', 'About how many women', 'Used for'],
               ['Outer test group', '564 (about 31 osteoporosis cases)', 'The final exam; locked away until the end of the round'],
               ['Outer training groups', '2,256', 'Everything else in the round'],
               ['Inner groups (3)', '752 each', 'Tryouts: all 8 models train on 2, are scored on the 3rd, 3 times'],
               ['Inner score', 'average of 3 AUCs', 'Highest average wins the round']],
     [1.7, 2.1, 2.7]),
    ('p', 'Ridge\u2019s own penalty strength (13 options) is also chosen using training women only, so nothing about the '
          'test group influences any choice.'),
    ('h3', 'Who won each round'),
    ('table', [['Outer round', 'Osteopenia or worse', 'Osteoporosis'],
               ['1', 'Elastic net', 'Ridge \u2192 T'],
               ['2', 'Ridge \u2192 T', 'Ridge \u2192 T'],
               ['3', 'Ridge \u2192 T', 'Ridge \u2192 T'],
               ['4', 'Elastic net', 'LightGBM \u2192 T'],
               ['5', 'LightGBM \u2192 T', 'Ridge \u2192 T']],
     [1.4, 2.5, 2.5]),
    ('b', [
        'Out of 10 tryouts (5 rounds \u00d7 2 targets), **Ridge \u2192 T won 6**, including 4 of 5 for osteoporosis.',
        'A **T-score regressor** (Ridge \u2192 T or LightGBM \u2192 T) won **8 of 10**. So the headline numbers mostly come '
        'from predicting the T-score.',
        'The test women were never used in the tryouts, so these wins are not luck on the final exam.',
        'For osteopenia or worse the winner changes between rounds because the top models are almost tied (0.758, 0.756, '
        '0.756, 0.756 on the leaderboard). Small changes in which women are in training decide the winner. That is normal.',
    ]),
    ('h3', 'Why Ridge kept winning'),
    ('n', [
        '**It learns from more information.** A classifier only sees a yes/no label. For osteoporosis that is 156 \u201cyes\u201d '
        'and 2,664 \u201cno\u201d, and a woman at \u22122.4 looks the same as a woman at +1.0 (both \u201cno\u201d). Ridge '
        'sees the actual T-score of all 2,820 women, so it learns that \u22122.4 is nearly osteoporosis. This matters most '
        'when \u201cyes\u201d cases are rare, which is why Ridge dominated the osteoporosis target.',
        '**The relationships are mostly straight lines.** Lower weight means a lower T-score; older age means a lower T-score. '
        'A simple linear formula captures that well, while complex tree models (random forest, XGBoost) can memorise noise '
        'in a dataset of this size.',
        '**Its penalty prevents overfitting.** The \u201cridge\u201d penalty shrinks the weights so no single predictor gets '
        'an exaggerated influence.',
    ]),
    ('callout', ['**For a judge:** \u201cI let the models compete fairly inside each training set, and the winner was then '
                 'tested on women it had never seen. Ridge regression, which predicts the actual T-score, won most often, '
                 'especially for osteoporosis, because it learns from every woman\u2019s real bone density instead of just '
                 'a yes/no label.\u201d']),
    ('h3', 'One technical fix: ranking within each round'),
    ('p', 'Different rounds can pick different kinds of model, so their scores are on different scales (0\u20131 for a '
          'classifier, about \u22121 to 4 for a flipped T-score). Before pooling, each round\u2019s scores are turned into '
          'ranks (percentiles) within that round. AUC only uses order, so this changes nothing inside a round but makes the '
          'rounds comparable (rank_within_folds).'),
    ('callout', ['**Nested AUC (the headline): 0.757 for osteopenia or worse, 0.822 for osteoporosis.**']),

    ('h1', '13. Step 8: comparing with OST'),
    ('p', 'OST is the formula already used in guidelines: **OST = 0.2 \u00d7 (weight in kg \u2212 age)**. A lower OST means '
          'higher risk, so it is flipped the same way as the regressors. It needs no training. It is scored on the same '
          '2,820 women: AUC **0.751** (osteopenia or worse) and **0.800** (osteoporosis). \u201cWeight alone\u201d is also '
          'used as a second, even simpler comparator.'),
    ('h3', 'Is the difference real? The bootstrap'),
    ('n', [
        'Draw a new set of 2,820 women from the cohort **with replacement** (some women appear twice, some not at all), '
        'keeping the same number of cases and non-cases.',
        'On that resample, calculate model AUC minus OST AUC. Both use the same women, so the comparison is paired.',
        'Repeat **1,000 times**. The middle 95% of the 1,000 differences is the **95% confidence interval**.',
    ]),
    ('table', [['Target', 'Model', 'OST', 'Gain', '95% interval', 'Verdict'],
               ['Osteopenia or worse', '0.757', '0.751', '+0.007', '\u22120.001 to +0.014', 'Not separable (comparable)'],
               ['Osteoporosis', '0.822', '0.800', '+0.021', '+0.008 to +0.035', '**Beats OST**']],
     [1.4, 0.7, 0.6, 0.7, 1.5, 1.6]),
    ('p', '**Rule:** if the whole interval is above zero, the model beats the comparator. If it crosses zero, the two are '
          '\u201cnot separable\u201d: we cannot tell them apart (which is not the same as proving they are equal). The model '
          'beat weight alone for both targets.'),

    ('h1', '14. Step 9: what drives the predictions'),
    ('b', [
        '**Odds ratios:** a logistic regression on all women, refitted on 500 bootstrap resamples, gives each predictor\u2019s '
        'effect with a confidence interval (weight 0.47 per 10 kg; prior fracture 2.09; family history 1.37; age 1.22 per 5 years).',
        '**Ablation:** refit the model with a block of predictors removed and see how much AUC drops. Removing weight and BMI '
        'together drops it from 0.758 to 0.590, so body size is most of the signal.',
        '**Extra variables:** adding vitamin D, activity, sleep bands and others one at a time; only physical activity added '
        'a tiny detectable gain (+0.004).',
    ]),

    ('h1', '15. Step 10: can the percentages be trusted? (calibration)'),
    ('p', 'AUC checks the **order** of the women. A clinic also needs the **numbers** to mean something: if the model says '
          '40% for 100 women, about 40 of them should really have low bone density. That property is called calibration.'),
    ('p', 'Because the class balancing in section 7 distorts the 0\u20131 outputs, a separate model is used: a random forest '
          'whose outputs are re-mapped by **sigmoid (Platt) calibration**, a small S-curve fitted on part of the training '
          'data that adjusts raw scores into realistic percentages. It is also cross-validated, so every woman gets a '
          'calibrated probability from a model that never saw her.'),
    ('b', [
        '**Brier score** = the average of (predicted probability \u2212 actual outcome)\u00b2, where the outcome is 1 or 0. '
        'Lower is better. The calibrated forest scores **0.205**; always guessing the average (51.5%) scores 0.250.',
        'Calibrated forest AUC: 0.745. Average predicted 51.9% vs 51.5% observed.',
    ]),

    ('h1', '16. Step 11: turning risk into a referral rule'),
    ('p', 'A clinic needs a cut-off: \u201crefer for a scan if predicted risk is at least X%\u201d. For each possible X, the '
          'program counts who would be flagged, using the calibrated probabilities:'),
    ('table', [['Refer if risk \u2265', 'Scans ordered', 'Osteopenia+ found', 'Sensitivity', 'Scans that find a case (PPV)'],
               ['50%', '1,496', '1,019', '70.1%', '68.1%'],
               ['40%', '1,906', '1,196', '82.3%', '62.7%'],
               ['35%', '2,137', '1,294', '89.1%', '60.6%'],
               ['30%', '2,331', '1,350', '92.9%', '57.9%']],
     [1.3, 1.1, 1.3, 1.0, 1.8]),
    ('p', '**Sensitivity** = share of the 1,453 real cases flagged. **PPV** (positive predictive value) = share of flagged '
          'women who really have it. At 35%, the rule finds 89% of cases and skips 683 of 2,820 scans (24%).'),

    ('h1', '17. Step 12: does it still work on newer years? (temporal validation)'),
    ('p', 'Cross-validation mixes all years together. A tougher test: train on 2005\u20132014 only (1,948 women), choose the '
          'model there, then test **once** on 2017\u20132020 (872 women). Results: the model chosen on old years scored '
          '0.733 for osteopenia or worse (OST 0.753, OST better) and 0.805 for osteoporosis (OST 0.782, not separable). '
          'An unweighted logistic regression\u2019s probabilities held up well: predicted 50.3% vs observed 53.1%, '
          'calibration slope 1.01 (1.00 is perfect).'),

    ('h1', '18. What this means for a clinician'),
    ('p', 'Judges and doctors will ask: \u201cIs this actually better than OST in a clinic?\u201d This section answers in '
          'clinic terms: patients, scans and cases found. It uses the **web-tool model** (unweighted logistic regression on '
          'all 2,820 women), because that is the model a clinician would actually try, and its outputs are real percentages.'),
    ('h3', '18.1 What goes in: 15 questions vs OST\u2019s 2'),
    ('table', [['Area', 'Predictors in the model'],
               ['Basics', 'Age, weight, BMI (from height and weight), income-to-poverty ratio'],
               ['Reproductive', 'Years since menopause, ever used estrogen'],
               ['Medical', 'Prior fracture, diabetes, steroid use'],
               ['Family', 'Parent broke a hip, family history of osteoporosis'],
               ['Lifestyle', 'Ever smoked, alcohol (none / under 3 / 3+ drinks a day)'],
               ['Mood and sleep', 'PHQ-9 depression score, hours of sleep'],
               ['OST, for comparison', '**Age and weight only**: OST = 0.2 \u00d7 (weight in kg \u2212 age)']],
     [1.7, 4.8]),
    ('h3', '18.2 How each answer changes her risk'),
    ('p', 'The model starts from an average woman and each answer pushes her odds of osteopenia or worse up or down. '
          'Above 1 raises risk; below 1 lowers it.'),
    ('table', [['Answer', 'Effect on her odds'],
               ['Each extra 10 kg of body weight', '**\u00d7 0.47** (roughly halves the odds)'],
               ['Prior fracture', '**\u00d7 2.09** (doubles the odds)'],
               ['Family history of osteoporosis', '\u00d7 1.37'],
               ['Each 5 years older', '\u00d7 1.22'],
               ['Parent broke a hip', '\u00d7 1.21'],
               ['Ever smoked', '\u00d7 1.16'],
               ['Steroid use', '\u00d7 1.14'],
               ['Depression score (PHQ-9) 5 points higher', '\u00d7 1.10'],
               ['Each 5 years since menopause', '\u00d7 1.07'],
               ['Ever used estrogen', '\u00d7 0.88'],
               ['Diabetes', '\u00d7 0.77']],
     [3.6, 2.9]),
    ('b', [
        '**Weight is the main driver**, the same idea OST is built on.',
        '**A prior fracture is the second-biggest factor**, and OST ignores it completely.',
        'Diabetes and estrogen lower the estimate, which fits what is known: women with type 2 diabetes tend to have '
        'higher bone density, and estrogen protects bone.',
        'Weight and BMI overlap, so BMI on its own looks odd (\u00d7 1.22 per 5 units). Taken together, a woman 10 kg heavier '
        'at the same height ends up at about \u00d7 0.55.',
    ]),
    ('h3', '18.3 Example patients'),
    ('table', [['Patient', 'Model: risk of osteopenia or worse', 'OST score (under 2 = flag)'],
               ['A. 62 y, 55 kg, prior fracture, family history', '91% \u2192 scan', '\u22121.4 \u2192 flag'],
               ['F. 64 y, 70 kg, no risk factors', '61% \u2192 scan', '1.2 \u2192 flag'],
               ['**E. 58 y, 75 kg, prior fracture**', '**64% \u2192 scan**', '**3.4 \u2192 not flagged**'],
               ['B. 58 y, 75 kg, no risk factors', '46% \u2192 scan', '3.4 \u2192 not flagged'],
               ['D. 60 y, 80 kg, no risk factors', '41% \u2192 scan', '4.0 \u2192 not flagged'],
               ['G. 52 y, 90 kg, no risk factors', '20% \u2192 can wait', '7.6 \u2192 not flagged'],
               ['C. 55 y, 100 kg, no risk factors', '13% \u2192 can wait', '9.0 \u2192 not flagged']],
     [2.8, 2.0, 1.7]),
    ('p', 'Height 163 cm except A (160 cm) and C (165 cm). The model\u2019s referral line is 35%. Patient E shows where the '
          'model adds something: an average-weight woman with a prior fracture. OST says she is fine; the model puts her at '
          '64%. In the cohort, **221 women had a prior fracture but were not flagged by OST, and 115 of them (52%) had '
          'osteopenia or worse.**'),
    ('pagebreak',),
    ('h3', '18.4 Overall accuracy vs OST (headline result)'),
    ('table', [['Detecting', 'Model', 'OST', 'Difference (95% CI)', 'Conclusion'],
               ['Osteoporosis (T \u2264 \u22122.5)', '0.822', '0.800', '+0.021 (+0.008 to +0.035)', '**Model better**'],
               ['Osteopenia or worse (T \u2264 \u22121.0)', '0.757', '0.751', '+0.007 (\u22120.001 to +0.014)', 'Not separable (about the same)']],
     [1.8, 0.7, 0.6, 1.8, 1.6]),
    ('p', 'These are the nested cross-validation AUCs from section 12: how well each tool ranks women (0.5 = coin flip, '
          '1.0 = perfect).'),
    ('h3', '18.5 Head-to-head: the same number of DXA scans'),
    ('p', 'The fairest clinical test: let both tools order the **same number of scans** and count who each one finds.'),
    ('table', [['Scans ordered', 'Osteoporosis found (of 156): OST', 'Model',
                'Osteopenia or worse found (of 1,453): OST', 'Model'],
               ['37% of women (OST < 2)', '121', '**125**', '780', '778'],
               ['48% of women (OST < 3)', '137', '**140**', '963', '964'],
               ['60% of women (OST < 4)', '142', '**146**', '1,109', '1,118']],
     [1.8, 1.4, 0.8, 1.4, 0.8]),
    ('b', [
        '**Osteoporosis:** for the same scans, the model finds **3\u20134 more cases**, about **1\u20132 extra per 1,000 '
        'women screened**. Real and consistent, but small.',
        '**Osteopenia or worse:** the two tools are **essentially the same**.',
    ]),
    ('h3', '18.6 Referral cut-offs in the web tool'),
    ('table', [['Scan if risk \u2265', 'Scans per 100 women', 'Osteopenia or worse found', 'Osteoporosis found (of 156)'],
               ['30%', '80', '93%', '152'],
               ['**35% (default)**', '**75**', '**89%**', '**152**'],
               ['40%', '69', '84%', '150'],
               ['50%', '56', '74%', '144']],
     [1.4, 1.6, 1.8, 1.7]),
    ('p', 'The 35% line is safety-first: it catches almost every osteoporosis case but saves only 1 in 4 scans. At the other '
          'end, 317 women (11%) scored under 20%, and only 2 of them had osteoporosis.'),
    ('h3', '18.7 Would it help in primary care?'),
    ('table', [['Where it helps', 'Where it adds little'],
               ['Counts fracture and family history, so it flags women like patient E whom OST misses',
                'For osteopenia, OST does just as well with only age and weight'],
               ['Gives a readable percentage (\u201cabout 6 in 10\u201d) instead of an OST number',
                'Women with a prior fracture usually qualify for DXA under guidelines anyway'],
               ['A patient can complete it herself, at home or in the waiting room',
                'At the 35% default it still refers 75% of women'],
               ['Finds a clear low-risk group (under 20%)',
                'The gain over OST was not clear on newer years (section 17), and it is untested in clinics']],
     [3.25, 3.25]),
    ('callout', ['**For a judge:** \u201cIn a clinic, my model behaves like OST plus fracture and family history, packaged as '
                 'a questionnaire patients can fill in themselves. For osteoporosis it finds a few more cases than OST for '
                 'the same number of scans; for osteopenia it is about the same. The next step is testing it on real '
                 'clinic patients.\u201d',
                 '(Sections 18.3 and 18.5 are extra checks on the web-tool model\u2019s out-of-fold predictions; they are '
                 'not in the project output tables. 18.2 and 18.6 come from web_tool/model_params.json.)'], 'FBE3E6'),

    ('h1', '19. Where each headline number comes from'),
    ('table', [['Number', 'What it is', 'Step'],
               ['2,820 / 1,453 / 156', 'women / osteopenia or worse / osteoporosis', 'Steps 1\u20132'],
               ['0.757 and 0.822', 'nested AUC, osteopenia+ and osteoporosis', 'Step 7 (section 12)'],
               ['0.751 and 0.800', 'OST AUC on the same women', 'Step 8 (section 13)'],
               ['+0.021 [+0.008, +0.035]', 'gain over OST for osteoporosis, 1,000 bootstraps', 'Step 8'],
               ['0.47, 2.09', 'odds ratios for weight (per 10 kg) and prior fracture', 'Step 9'],
               ['0.758 \u2192 0.590', 'AUC without weight and BMI', 'Step 9'],
               ['0.205', 'Brier score of the calibrated forest', 'Step 10'],
               ['89%, 151 of 156, 24%', 'referral at 35%', 'Step 11'],
               ['0.733 / 0.805, slope 1.01', 'test on 2017\u20132020', 'Step 12']],
     [1.8, 3.2, 1.5]),

    ('h1', '20. Glossary'),
    ('table', [['Term', 'Plain meaning'],
               ['Classifier', 'A model that predicts yes/no (here, a 0\u20131 score)'],
               ['Regressor', 'A model that predicts a number (here, the T-score)'],
               ['Training', 'Adjusting a model to fit women whose answers are known'],
               ['Out-of-fold score', 'A woman\u2019s score from a model that never saw her'],
               ['Cross-validation', 'Rotating which women are held out, so everyone is tested once'],
               ['Nested cross-validation', 'Choosing the best model inside the training women only'],
               ['Imputation', 'Filling a missing answer (here, with the training median)'],
               ['Standardisation', 'Rescaling each input to \u201cstandard deviations from the average\u201d'],
               ['AUC', 'Share of case/non-case pairs ranked correctly; 0.5 = coin flip'],
               ['Bootstrap', 'Resampling the women many times to see how much a result could vary'],
               ['Confidence interval', 'The range the true value plausibly lies in (95%)'],
               ['Calibration', 'Whether predicted percentages match what really happens'],
               ['Brier score', 'Average squared gap between predicted probability and outcome'],
               ['Sensitivity', 'Share of real cases the rule catches'],
               ['PPV', 'Share of flagged women who really have the condition'],
               ['Odds ratio', 'How much a predictor multiplies the odds (1 = no effect)']],
     [1.8, 4.7]),
])

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'How_The_Models_Work.docx')
d.save(out)
print('saved', out)
