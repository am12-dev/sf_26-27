"""Briefing document for the specialist: how our ML-vs-OST result compares with published research,
and the questions we want their advice on before presenting to judges.

Run:  python build_specialist_briefing.py   ->  Specialist_Briefing_Literature_Comparison.docx
Numbers come from outputs/*.csv (nested_cv_verdict, temporal_validation, auc_decomposition,
prespecified_arms, referral_table) and extra_reading/literature_ml_vs_ost.md.
"""
from docgen import new_document, render, toc

OUT = 'Specialist_Briefing_Literature_Comparison.docx'

B = []
add = B.append
_q = [0]


def numbered(items, prefix=''):
    out = []
    for it in items:
        _q[0] += 1
        out.append(('p', f'**{prefix}{_q[0]}.** ' + it))
    return out


def addq(items, prefix='Q'):
    for blk in numbered(items, prefix):
        add(blk)

# ---------------------------------------------------------------- 0. purpose
add(('callout', [
    '**Why I am sharing this.** My models barely beat the OST formula (0.2 × (weight − age)): a small '
    'but real gain for osteoporosis, none detectable for osteopenia or worse. Most published papers say machine '
    'learning beats OST, often by more. '
    'This document sets out what those papers actually found, how my study compares, and why the '
    'results look different. Section 8 lists the questions I would like your advice on, '
    'mainly **how to present this to the judges.**',
    '**Status.** Updated 21 December 2026: the study now includes women of all races (2,820), not only non-Hispanic White women (1,111). The original White-only numbers are shown for comparison. The slides use the all-races results; I will adjust the framing after we talk.',
]))

# ---------------------------------------------------------------- 1. our study
add(('h1', '1. My study in one page'))
add(('p', 'Data: NHANES (US national health survey), five cycles from 2005 to March 2020. The cohort is '
          '**2,820 postmenopausal women of all races aged 50–65 with hip DXA scans** (1,111 White, 660 Black, '
          '441 Mexican American, 315 other Hispanic, 293 other or multiracial). The outcome is '
          'the lower of the femoral-neck and total-hip T-scores. There are 15 questionnaire and exam '
          'predictors, with no blood tests or imaging.'))
add(('table', [
    ['Item', 'Osteopenia or worse (T ≤ −1.0)', 'Osteoporosis (T ≤ −2.5)'],
    ['Cases', '1,453 of 2,820 (51.5%)', '156 of 2,820 (5.5%)'],
    ['Best model, nested cross-validation AUC', '0.757', '0.822'],
    ['OST formula AUC, same women', '0.751', '0.800'],
    ['Difference (model − OST), 95% CI', '+0.007 [−0.001, +0.014]', '+0.021 [+0.008, +0.035]'],
    ['One-sided p', '0.044', '<0.001'],
    ['Verdict', '**Not separable**', '**Small, detectable gain**'],
    ['Temporal test (train 2005–14, test 2017–20): model chosen on training years vs OST', '0.733 vs 0.753 (−0.020 [−0.035, −0.004]): **OST better**',
     '0.805 vs 0.782 (+0.024 [−0.006, +0.051]): not separable'],
    ['Same temporal test, plain logistic regression', '0.762 vs 0.753 (+0.010 [−0.003, +0.023])', '0.802 vs 0.782 (+0.020 [−0.012, +0.051])'],
    ['With race added as a predictor (sensitivity)', '0.768 (+0.017 [+0.007, +0.026])', '0.820 (+0.020 [+0.001, +0.038])'],
    ['Original White-only cohort (1,111 women)', '0.747 vs 0.739 (+0.008, not separable)', '0.786 vs 0.780 (+0.007, not separable)'],
], [2.4, 2.0, 2.0]))
add(('p', '**Other main findings:**'))
add(('b', [
    'Weight is the strongest predictor (odds ratio 0.47 per 10 kg). Taking out weight and BMI drops the AUC from '
    '0.758 to 0.590. A model using **only age and weight** reaches 0.750, essentially OST (0.751).',
    'Seven pre-specified add-on variable sets (vitamin D intake, serum vitamin D, rheumatoid arthritis, '
    'depression cutoff, physical activity, sleep): only physical activity added a detectable gain, +0.004.',
    'Calibration on the later survey years was good: slope 1.01, predicted 50.3% vs observed 53.1%.',
    'Within each race group, the model is within about 0.03 of OST for osteopenia or worse.',
    '**Data-integrity finding:** the 2017–18 NHANES cycle and the 2017–March 2020 cycle contain the same 176 '
    'women under different IDs. With those duplicates left in, my Random Forest "beat" OST by **+0.089** '
    '[+0.070, +0.107] (AUC 0.836 vs 0.747) in the White-only analysis. Once they are removed, the gain disappears. The all-races cohort has no duplicates.',
]))

# ---------------------------------------------------------------- 2. what literature says
add(('h1', '2. What published studies report'))
add(('p', 'I found 12 studies that compared a machine-learning or multivariable model against OST (or OSTA, the '
          'same formula validated in Asian populations) on the same patients. **All 12 report the ML model '
          'ahead on the point estimate.** The detail behind that headline is what matters:'))
add(('table', [
    ['Study', 'Population', 'Best model AUC', 'OST AUC', 'Gain', 'Was the gain formally tested?', 'Validation'],
    ['Yoo 2013', 'Korea, postmenopausal women (1,674)', '0.827', '0.806', '+0.021', 'Yes (fold-level test, p=0.037). LR 0.809 also ≈ OST', 'Single split'],
    ['Erjiang 2021', 'Ireland, DXA referral clinic, women', '0.833', '0.810', '+0.023', 'CIs only; they overlap. Authors call the gain "small"', 'Single split'],
    ['Qiu 2024', 'Louisiana, men + women, T ≤ −1', '0.848', '0.819', '+0.029', 'No. OST best of all models in a 2,000-person subsample', 'Repeated splits'],
    ['Zhang 2025', 'NHANES men + women → China external', '0.828', '0.781', '+0.047', 'Yes (DeLong p<0.001)', 'External cohort'],
    ['Ou Yang 2021', 'Taiwan health check, women', '0.811', '0.734', '+0.077', 'Yes. LR and KNN *not* significantly better than OSTA', 'Single split'],
    ['Suh 2023', 'NHANES + KNHANES, men + women', '0.851', '0.759', '+0.09', 'No. Uses a 3-class "micro-averaged" AUC, not comparable', '5-fold CV'],
    ['Wang P 2025', 'Tibet, women', '0.848', '0.739', '+0.11', 'No. RF training AUC 1.000 (overfit)', 'Single split'],
    ['Bui 2022', 'Vietnam, women, includes blood tests', '0.854', '0.654', '+0.20', 'CIs only. OSTA unusually weak', 'Single split'],
    ['Huang WC 2025', 'Taiwan, men + women', '0.77 (women)', '0.55', '+0.22', 'Yes. OSTA ≈ 0.5 suggests it was mis-applied', 'Second cohort'],
    ['Teng 2026', 'Shanghai hospital, 8 blood markers', '0.94', 'not given', '—', 'No', '2 external cohorts'],
    ['Kim 2013, Je 2025', 'Korea', '0.83–0.84', 'not given', '—', 'Unverified / no', 'Single split'],
], [0.85, 1.45, 0.65, 0.55, 0.5, 1.6, 0.85]))
add(('h2', 'The pattern'))
add(('n', [
    '**When OST performs normally (AUC about 0.73–0.82), the published ML gain is small: about +0.02 to +0.05.** '
    'Yoo, Erjiang, Qiu and Zhang all fall here.',
    '**The large gains (+0.10 to +0.22) come from studies where OST did unusually badly** (0.51–0.65), from added '
    'blood tests or imaging, or from obvious overfitting.',
    '**Formal testing is rare.** Only 4 of the 12 ran a paired test of the difference. Where they did, some ML models '
    'were not significantly better than OST (Ou Yang, women).',
    '**None used nested cross-validation**, and only 3 tested on a separate cohort. Where external validation was done '
    'in this field, AUC usually fell by 0.01–0.09.',
    '**Most pool men and women.** Sex is a strong predictor on its own, which raises AUC, but OST does not use sex.',
]))
add(('callout', '**In one sentence:** the published studies say "ML beats OST" but, in the better-designed ones, '
                'the gain is small (+0.02 to +0.05) and often not formally tested. My osteoporosis gain (+0.021, formally '
                'tested) is at the bottom of that range; my osteopenia+ gain (+0.007) is below it, with a confidence '
                'interval that includes zero.'))

# ---------------------------------------------------------------- 3. reviews
add(('h1', '3. What the systematic reviews say'))
add(('p', 'Reviews that pool many studies are the strongest evidence. All four I found point in the same direction.'))
add(('table', [
    ['Review', 'What it covered', 'Key finding'],
    ['**Nayak 2015**, Osteoporos Int', 'Meta-analysis of clinical risk tools (108 references)',
     '"Simpler instruments, such as OST, generally performed as well as or better than more complex instruments."'],
    ['**Christodoulou 2019**, J Clin Epidemiol', '71 studies, 282 comparisons of ML vs logistic regression across medicine',
     'In comparisons at **low risk of bias**, no ML advantage (logit AUC difference 0.00, 95% CI −0.18 to 0.18). '
     'The apparent ML advantage appeared only in high-risk-of-bias studies.'],
    ['**Huang 2026**, BMC Musculoskelet Disord 27:77', 'Meta-analysis of 21 studies of postmenopausal osteoporosis models (45,383 women)',
     'Pooled AUC 0.77. **Regression 0.75 vs ML 0.74.** All models rated high risk of bias; only 4 externally '
     'validated; only 3 reported calibration.'],
    ['**Shim 2020**, Arch Osteoporos', 'Korean postmenopausal women (1,792), honest 5-fold CV',
     'All models 0.65–0.74; best ML (neural net) 0.743 vs logistic regression 0.727.'],
], [1.6, 2.0, 2.9]))
add(('h2', 'Huang 2026 in more detail'))
add(('p', 'This is the most recent and most directly relevant review, so I want to describe it accurately.'))
add(('b', [
    '**What it is:** a systematic review and meta-analysis (PROSPERO CRD42023455160). Seven databases searched to August '
    '2023. Studies of postmenopausal women, at least 100 participants, outcome osteoporosis (T ≤ −2.5).',
    '**What it found:** pooled AUC 0.77 (0.74–0.79); regression models 0.75 (0.73–0.77); ML models 0.74 (0.71–0.77); '
    'externally validated models 0.74. Between-study variation was extreme (I² = 99%).',
    '**How the authors present it:** positively. Their conclusion says the models "demonstrated promising performance" but '
    'that the field has "a high risk of bias and limited external validation." They **do not** state that ML is no better '
    'than regression. That is my reading of their subgroup numbers.',
    '**Limits for my purposes:** it does not compare against OST; it covers osteoporosis only, not osteopenia; most studies '
    'are East Asian; and there are some internal inconsistencies in the text.',
]))
add(('callout', 'Note: I read the abstract, aims, methods and conclusion directly from the open-access version '
                '(PMC12857129). I took the pooled subgroup numbers from a summary of the results section. I will check them '
                'against the paper\'s tables before quoting them in writing.', 'FBE9EB'))

# ---------------------------------------------------------------- 4. why bigger gains
add(('h1', '4. Why some studies report bigger ML gains'))
add(('p', 'These are the reasons I identified for the difference between those papers and my result. I would value your '
          'view on whether they are fair.'))
add(('table', [
    ['Reason', 'Effect on reported gain', 'Example'],
    ['Single train/test split, no nested CV', 'Model choice and tuning are partly fitted to the test data, giving an optimistic AUC', 'Most of the 12 studies'],
    ['Men and women pooled', 'Sex alone predicts bone density; ML can use it but OST cannot', 'Qiu 2024, Zhang 2025, Suh 2023'],
    ['Extra inputs (blood tests, genetics, X-ray images)', 'A different question: not "survey only" screening', 'Bui 2022, Teng 2026, Je 2025'],
    ['OST implemented or performing poorly', 'Makes any model look good by comparison', 'Huang WC 2025 (OSTA 0.51–0.55)'],
    ['No formal test of the difference', 'Small gains reported as wins without showing they are beyond chance', '8 of 12 studies'],
    ['Data leakage', 'Test patients (or near-copies) leak into training', 'Si 2025 (balancing before split, AUC 0.97), Carvalho 2025 (outcome defined partly by predictors)'],
    ['**Duplicate records across survey cycles**', 'The same person in training and testing', '**My own data:** +0.089 with duplicates, +0.016 without'],
], [1.9, 2.6, 2.0]))
add(('p', 'The last row is the strongest evidence I have. My own pipeline produced a "big ML win" that disappeared once '
          'the 176 duplicated women were removed. None of the NHANES papers I checked reported de-duplicating '
          'respondents across cycles.'))

# ---------------------------------------------------------------- 5. comparable vs different
add(('h1', '5. How my study is comparable, and how it differs'))
add(('h2', 'Where my results agree with the literature'))
add(('b', [
    'My AUCs (0.757 osteopenia+, 0.822 osteoporosis) sit in the normal published range. The Huang 2026 pooled '
    'osteoporosis AUC is 0.77.',
    'My OST AUCs (0.751, 0.800) match published OST values in comparable populations (0.73–0.82).',
    'My ML gains are in the same direction as every study: +0.021 for osteoporosis (detectable), +0.007 for '
    'osteopenia+ (not separable). Both are at or below the low end of the published range.',
    'Adding race helped osteopenia+ (+0.017), consistent with the pattern that ML gains appear when groups with different '
    'baseline bone density are pooled, because OST cannot use group information.',
    'Logistic regression did as well as tree-based ML, matching Yoo 2013, Ou Yang 2021, Shim 2020, Christodoulou 2019 '
    'and Huang 2026.',
    'Weight and age dominate, matching the predictors that recur across the field.',
]))
add(('h2', 'Where my study differs'))
add(('table', [
    ['Feature', 'Typical published study', 'My study'],
    ['Population', 'Often men + women; wide age range; Asian or referral clinic', 'Postmenopausal US women of all races aged 50–65 (women only, narrow age band)'],
    ['Predictors', 'Sometimes labs, genetics or imaging', 'Questionnaire and exam only (same kind of data as OST)'],
    ['Validation', 'Single random split', 'Nested CV (5 × 3), paired bootstrap of the difference (1,000 resamples), temporal test on later years'],
    ['Test vs OST', 'Usually none; reported as a point estimate', 'Pre-specified paired test with 95% CI'],
    ['Data checks', 'Not reported', 'Found and removed 176 duplicated respondents'],
    ['Calibration', 'Rarely reported', 'Reported (slope 1.01 on later years)'],
    ['Outcome', 'Mostly osteoporosis only', 'Osteopenia+ (primary) and osteoporosis'],
    ['Sample size', 'Often 3,000–13,000', '2,820 (156 osteoporosis cases; 16–76 per race group)'],
], [1.3, 2.4, 2.8]))
add(('p', '**Honest caveats:** for osteopenia+ I cannot rule out a true gain of up to about +0.014, so the right statement '
          'is that I could not **detect** a gain, not that there is none. For osteoporosis the gain is real but small, and it '
          'did not reach significance on the later-years test. For osteopenia+, the model chosen on the earlier years '
          'actually did worse than OST on the later years (logistic regression tied OST), so the edge is fragile.'))

# ---------------------------------------------------------------- 6. what it means
add(('h1', '6. What I think the result means'))
add(('b', [
    '**For screening:** a free formula needing only a bathroom scale and a birth date captures nearly all of the '
    'information a 15-variable ML model can extract from routine questions. The model adds a small amount for '
    'osteoporosis. That supports continued use of OST, with a model as an optional refinement.',
    '**For research:** claims that ML improves on OST need nested validation and a formal test of the difference. With those '
    'in place, the improvement in my data was small for osteoporosis and not detectable for osteopenia+.',
    '**For data science:** the duplicate-record problem is a concrete, reproducible example of how leakage inflates results, '
    'and it affects anyone merging these two NHANES cycles.',
]))

# ---------------------------------------------------------------- 7. framing options
add(('h1', '7. Ways I could frame this for the judges'))
add(('p', 'Judges may hear "the ML model barely beat a simple formula" and conclude the project failed. These are the '
          'framings I am considering:'))
add(('table', [
    ['Option', 'Headline', 'Strengths', 'Risks'],
    ['A. Strict test', '"Is machine learning worth it? A strict test of osteoporosis screening without a scan"',
     'Puts the rigour first; the null result becomes the finding', 'Judges may still want a "win"'],
    ['B. Confirming the simple tool', '"A free two-number formula does almost as well as machine learning"',
     'Clear clinical message; supports guidelines', 'Could sound like "I proved nothing new"'],
    ['C. Hidden leakage', '"How a data error made ML look better than it is"',
     'Most novel part; strong story (+0.089 → +0.016)', 'Shifts focus away from the medical question'],
    ['D. Combined', 'Lead with A, use C as the turning point, end with B as the clinical take-away',
     'Uses all three strengths', 'More to fit into the time limit'],
], [1.2, 2.0, 1.7, 1.6]))
add(('p', '**Wording I plan to use:** "a small but detectable gain for osteoporosis", "not separable from OST for '
          'osteopenia or worse", "at the low end of what the better-designed studies report."'))
add(('p', '**Wording I plan to avoid:** "beats OST" without the size, "equivalent to OST" (I did not run an equivalence '
          'test), "the model doesn\'t work", and "published studies are wrong."'))
add(('p', '**Possible one-line comparison with the literature:**'))
add(('callout', '"Published studies report that machine learning beats OST, but in the better-designed ones the gain is small '
                '(about 0.02 to 0.05 AUC) and is rarely tested formally. When I tested it formally with nested '
                'cross-validation, the gain in my data was 0.021 for osteoporosis and 0.007 for osteopenia or worse, the '
                'second too small to separate from chance. Three systematic '
                'reviews also found that simpler models performed about as well as complex ones."'))

# ---------------------------------------------------------------- 8. questions
add(('h1', '8. Questions I would like your advice on'))
add(('h2', 'Framing'))
addq([
    'Which framing in Section 7 would you lead with for science fair judges (A, B, C or D)?',
    'Is it fair to say "published studies show ML barely beats OST," or is that too strong? Would "the gains reported '
    'in the better-designed studies are small" be safer?',
    'How should I respond if a judge asks, "So what was the point, if the formula does almost as well?"',
    'How should I present the race analysis? My headline model leaves race out; adding race improves osteopenia+ '
    'slightly. Is that the right choice, and how should I discuss race in clinical tools?',
    'Should the duplicate-record finding be a main result or a supporting methods point?',
])
add(('h2', 'Clinical interpretation'))
addq([
    'From a clinician\'s point of view, is a 0.021 AUC gain for osteoporosis meaningful? What size of improvement '
    'would change practice?',
    'Is it right to describe OST as "good enough" for screening in this population, given its low specificity (around 41% in Nayak 2015)?',
    'Does my referral analysis (scanning the top half finds 991 of 1,453 cases vs about 727 at random) make sense as a '
    'clinical illustration?',
    'Is osteopenia (T ≤ −1.0) a reasonable primary target, or will judges see osteoporosis as the outcome that matters?',
])
add(('h2', 'Literature and methods'))
addq([
    'Is my reading of Huang 2026 fair: that its regression vs ML numbers (0.75 vs 0.74) support my finding, even though '
    'the authors do not state that conclusion?',
    'Is it fair to point out leakage problems in specific published papers (Si 2025, Carvalho 2025), or should I describe '
    'them in general terms only?',
    'Are there key papers or guidelines (USPSTF, ISCD, Bone Health & Osteoporosis Foundation) I should cite that I have missed?',
    'My later-years test showed the model chosen on earlier years did worse than OST for osteopenia+. How prominently '
    'should I present that?',
])

# ---------------------------------------------------------------- 9. to verify
add(('h1', '9. Items I still need to verify'))
add(('b', [
    'Huang 2026 subgroup numbers (0.75 / 0.74, I² 99%): check against the paper\'s tables.',
    'Zhang 2025 (closest NHANES analogue): I read only the abstract; NHANES cycles and the full method are unverified.',
    'Kim 2013 sample size, Je 2025 numeric OST AUC and Teng 2026 OSTA AUC: not available in what I could access.',
    'Correction: in an earlier version of this briefing I called the manuscript\'s all-races numbers (0.757 / 0.822) stale. '
    'They are correct. The run that gave 0.712 had a scoring bug, now fixed. The manuscript still describes the '
    'White-only cohort as the main analysis and needs updating to all races.',
]))

# ---------------------------------------------------------------- 10. refs
add(('h1', '10. References'))
_q[0] = 0
addq([
    'Yoo TK et al. Yonsei Med J 2013. PMC3809875',
    'Ou Yang WY et al. IJERPH 2021. PMC8305021',
    'Erjiang E et al. J Clin Densitom 2021. PMID 33187864',
    'Bui HM et al. Sci Rep 2022. PMC9684431',
    'Suh B et al. J Med Internet Res 2023. PMC9883743',
    'Qiu C et al. Front Artif Intell 2024. PMC11196804',
    'Je M et al. BMC Womens Health 2025. PMC11951505',
    'Huang WC et al. Bone Rep 2025. PMC11783436',
    'Wang P et al. Sci Rep 2025. PMC11958675',
    'Zhang Y et al. Arch Osteoporos 2025. PMID 41123741',
    'Teng X et al. EClinicalMedicine 2026. PMC13092471',
    'Kim SK et al. IEEE EMBC 2013. PMID 24109656',
    'Si Z et al. BMC Res Notes 2025. PMC11899459',
    'Carvalho FR, Gavaia PJ. Comput Biol Med 2025. PMID 40328025',
    'Shim JG et al. Arch Osteoporos 2020. PMID 33097976',
    'Nayak S et al. Osteoporos Int 2015. PMC4401628',
    'Christodoulou E et al. J Clin Epidemiol 2019. PMID 30763612',
    'Huang et al. BMC Musculoskelet Disord 2026;27:77. PMC12857129',
], prefix='')


def main():
    d = new_document('ML vs the OST Formula: How My Results Compare with Published Research',
                     'Briefing for discussion with my specialist mentor, before the state science fair')
    render(d, B[:1])
    from docx.shared import Pt
    from docgen import NAVY
    r = d.add_paragraph().add_run('Contents'); r.bold = True; r.font.size = Pt(18); r.font.name = 'Cambria'; r.font.color.rgb = NAVY
    toc(d)
    d.add_page_break()
    render(d, B[1:])
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    d.save(out)
    print('wrote', out)


if __name__ == '__main__':
    main()
