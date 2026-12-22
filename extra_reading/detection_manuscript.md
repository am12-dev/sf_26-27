# Machine-Learning Identification of Low Bone Mineral Density from Primary-Care-Available Information in Postmenopausal Women Aged 50–65: A Cross-Sectional NHANES Study

**Draft manuscript** · 21 December 2026 · Author: [student name] · Clinical adviser: [specialist name]

*Updated 21 December 2026: the main analysis now includes postmenopausal women of all races and
ethnicities (the previous draft included non-Hispanic White women only). Section 5 describes planned
work.*

---

## Abstract

**Background.** Osteoporosis is often undiagnosed in women younger than 65, because routine DXA
screening starts at 65. The 2025 USPSTF recommendation asks clinicians to identify at-risk younger
postmenopausal women before referring them for DXA, but primary care has few simple tools for this.
This study aimed to develop and internally validate a machine-learning model that identifies
osteopenia and osteoporosis using only information available at a primary-care visit, with no imaging
or laboratory tests.

**Methods.** We analysed postmenopausal women of all races and ethnicities aged 50–65 with hip DXA
from five NHANES cycles (2005–2020; n = 2,820). Outcomes were the lower of the femoral-neck and
total-hip T-scores: ≤ −1.0 (osteopenia or worse) and ≤ −2.5 (osteoporosis). Fifteen predictors were
selected with an osteoporosis specialist: demographics, measured body size, reproductive history,
medical and family history, lifestyle, mood and sleep. Race was not a predictor in the main model.
Eight algorithms were compared. Performance was estimated by nested 5-fold cross-validation and
compared with the Osteoporosis Self-Assessment Tool (OST) using a paired bootstrap, together with
calibration, DXA referral and race- and ethnicity-specific analyses. Temporal validation trained on
2005–2014 and tested on 2017–March 2020. A duplicate-respondent audit was built into the pipeline.

**Results.** Of the 2,820 women, 1,453 (51.5%) had osteopenia or worse and 156 (5.5%) had
osteoporosis.

- **Osteopenia or worse:** nested-CV AUC **0.757**, against 0.751 for OST (difference +0.007, 95% CI
  −0.001 to +0.014; not statistically separable).
- **Osteoporosis:** nested-CV AUC **0.822**, against 0.800 for OST (difference +0.021, 95% CI +0.008
  to +0.035).
- Logistic regression performed as well as the tree-based and boosted models.
- Predicted risks were well calibrated: Brier score 0.205, against 0.250 for a constant prediction.
- **Temporal validation** (train 2005–2014, n = 1,948; test 2017–2020, n = 872): the algorithm chosen
  on the training cycles scored **0.733** for osteopenia or worse, below OST (0.753; difference
  −0.020, 95% CI −0.035 to −0.004), and **0.805** for osteoporosis (OST 0.782; not separable).
  Logistic regression scored 0.762 and 0.802. Calibration held (slope 1.01; 50% predicted vs 53%
  observed).
- At a 35% risk threshold, the model identified 89.1% of women with osteopenia or worse while avoiding
  24% of DXA scans.
- Lower body weight was the dominant predictor (adjusted OR 0.47 per 10 kg). Prior fracture, family
  history of osteoporosis, older age and longer time since menopause were also independently
  associated.
- Within each of five race and ethnicity groups, the AUC for osteopenia or worse was within 0.03 of
  OST's. Adding race as a predictor raised the overall AUC to 0.768.

**Conclusions.** A model built only on information available at a primary-care visit identified
postmenopausal women aged 50–65 of all races with low bone density, with acceptable discrimination and
good calibration. It outperformed OST for osteoporosis and was comparable to OST for osteopenia or
worse, and on a later survey cycle the selected model did not beat OST. Body weight and age carried
most of the signal. OST remains a reasonable first step; the model's added value lies mainly in
calibrated probabilities and explicit referral thresholds. External validation is needed before
clinical use.

**Keywords:** osteoporosis; osteopenia; machine learning; screening; postmenopausal women; NHANES;
primary care; bone mineral density

---

## 1. Introduction

Osteoporosis is a common skeletal disease of low bone mass and deteriorated bone structure. It raises
fracture risk and is often silent until the first fracture. In the United States, most screening
guidance starts routine DXA at age 65. Women aged 50–64 are screened only if they're judged to be at
increased risk, so many women with low bone density in this age group are never identified.

The 2025 USPSTF recommendation advises clinicians to use a clinical risk assessment before DXA in
postmenopausal women younger than 65. Existing tools discriminate only moderately in this age group.
In the Women's Health Initiative Bone Density Substudy of women aged 50–64, AUCs for osteoporosis at
any site were 0.63–0.66 (Zheng et al., 2025). Primary care needs a way of identifying these women from
information it already collects.

Machine learning (ML) has been used increasingly to predict low bone density from clinical data.
Reported AUCs vary widely, from about 0.65 to above 0.95. Much of that variation comes from study
design:

- including men or a wide age range
- adding laboratory or imaging inputs
- defining the outcome by self-reported diagnosis rather than DXA
- validating on a single random split

Among clinical-predictor models in postmenopausal women, a 2026 systematic review found a pooled AUC
of about 0.77 (Huang et al., 2026). ML and regression performed similarly (0.74 and 0.75).

This study aimed to develop and internally validate an ML model that identifies **osteopenia** and
**osteoporosis** in postmenopausal women aged 50–65 of all races and ethnicities, using only
information available at a primary-care visit, and to compare it formally with OST. We also aimed to:

- identify which factors drive the predictions
- check whether predicted risks are calibrated
- translate performance into DXA referral numbers a clinic could use

---

## 2. Methods

### 2.1 Data source and study design

This is a cross-sectional analysis of the National Health and Nutrition Examination Survey (NHANES).
NHANES is a nationally representative US survey that combines interviews, a physical examination and,
in selected cycles, hip DXA. We used the five cycles with femoral-neck DXA: 2005–2006, 2007–2008,
2009–2010, 2013–2014 and 2017–March 2020. The study follows the TRIPOD+AI reporting guideline (Collins
et al., 2024).

NHANES pooled the complete 2017–2018 sample into the 2017–March 2020 files under new respondent IDs.
So the separate 2017–2018 release was not used, to avoid counting the same women twice (Section 2.7).

### 2.2 Participants

| Step | Remaining |
|---|---|
| NHANES respondents, five cycles | 56,769 |
| Female | 28,644 |
| Aged 50–65 | 4,317 |
| Femoral-neck DXA available | 3,318 |
| Excluded: menstrual period in the past 12 months | −357 |
| Excluded: menopausal status unknown | −141 |
| Analysis cohort | 2,820 |

Women of all races and ethnicities were included. Postmenopausal status was defined as no menstrual
period in the past 12 months. Race and ethnicity were taken from the NHANES self-reported categories:
non-Hispanic White (1,111 women), non-Hispanic Black (660), Mexican American (441), other Hispanic
(315), and other or multiracial, including Asian (293).

### 2.3 Outcomes

T-scores were calculated against the NHANES III young non-Hispanic White female reference (Looker et
al., 1998), for women of every race and ethnicity, as the ISCD recommends. Following the WHO/ISCD
convention, the lower of the femoral-neck and total-hip T-scores defined each woman's status. There
were two binary outcomes:

- **Osteopenia or worse:** T ≤ −1.0. Primary outcome; the "early identification" target.
- **Osteoporosis:** T ≤ −2.5. Secondary outcome; the treatment-level target.

### 2.4 Predictors

Predictors were limited to information a primary-care clinician can collect by asking the patient or
measuring at the visit. Imaging and laboratory results were excluded. The list was agreed with an
osteoporosis specialist before modelling.

| Domain | Predictors |
|---|---|
| Demographic | Age; poverty income ratio |
| Body size (measured) | Weight; BMI |
| Reproductive | Years since menopause; ever used estrogen |
| Medical history | Diabetes; any prior fracture; oral steroid use |
| Family history | Parental hip fracture; family history of osteoporosis |
| Lifestyle | Ever smoked; alcohol (none / < 3 / ≥ 3 drinks per day) |
| Mood and sleep | PHQ-9 depression score; sleep hours |

That gives 15 predictors and 16 model columns. Race and ethnicity were not predictors in the main
model; they were added only in a sensitivity analysis (Section 2.6). "Refused" and "don't know"
answers were set to missing. Missing values were filled with the median, learned within each training
fold only. No predictor was missing for more than 14.6% of women. DXA-derived variables were blocked
from every model by a fixed allow-list and an automatic check.

### 2.5 Model development

Eight algorithms were trained:

- **Five classifiers on the binary outcome:** logistic regression (L2), elastic-net logistic
  regression, random forest, LightGBM and XGBoost.
- **Three regressors on the continuous T-score:** ridge regression, random forest and LightGBM. Their
  predicted T-score was used as the risk score.

The boosted models were constrained to depth 2 to limit overfitting. Class imbalance was handled with
balanced class weights.

### 2.6 Model validation and evaluation

- **Discrimination:** AUC under **nested 5-fold cross-validation**. In each outer fold, the algorithm
  was chosen by an inner 3-fold cross-validation on the training data only, then scored on the
  held-out fold. The nested AUC is the primary estimate. It isn't inflated by picking the best of
  eight models.
- **Comparison with OST:** OST, 0.2 × (weight in kg − age), was scored on the same women. The AUC
  difference was estimated with a paired stratified bootstrap (1,000 replicates). A difference was
  called detectable only when its 95% CI excluded zero. Body weight alone was a second comparator.
- **Calibration:** a reliability curve and Brier score for a sigmoid-calibrated random forest,
  computed on out-of-fold predictions.
- **Clinical utility:** sensitivity, PPV, cases missed and DXA scans avoided across a range of risk
  thresholds.
- **Interpretation:**
  - adjusted odds ratios with bootstrap 95% CIs
  - permutation importance
  - refitting without single predictors (Holm-corrected) and without whole predictor groups
- **Pre-specified extensions:** seven additional predictor sets were written down before testing. Each
  was compared with a base model refitted on the same women:
  - dietary and supplement vitamin D and calcium
  - serum 25(OH)D
  - rheumatoid arthritis
  - depression (PHQ-9 ≥ 10)
  - two physical-activity measures
  - sleep in five categories
- **Temporal validation:** following Xu et al. (2024), the four earlier cycles (2005–2014) formed the
  training set and the most recent cycle (2017–March 2020) was held out and used once. The algorithm
  was chosen by 5-fold cross-validation on the training cycles only, and that choice was scored on the
  test cycle; the 2017–2020 data played no part in choosing it. The difference from OST was estimated
  with a paired stratified bootstrap (1,000 replicates). Calibration was assessed with an unweighted
  logistic regression on the same predictors, because balanced class weights shift predicted
  probabilities by design. We report mean predicted against observed risk (calibration-in-the-large),
  the calibration slope and the Brier score.
- **Race and ethnicity:** AUCs for the model and OST were computed within each group from the pooled
  out-of-fold predictions. A sensitivity model added race and ethnicity as predictors.
- **Sample size:** events per predictor were checked against a minimum of 10 (Riley et al., 2020).
- **Reproducibility:** fixed random seed. The full pipeline reproduces exactly from public data.

### 2.7 Data-integrity audit

In an earlier version of the analysis, 176 women appeared twice under different respondent IDs,
because of the overlapping 2017–2018 and 2017–March 2020 releases. Duplicates were removed. The
pipeline now checks a physical fingerprint (both BMD values, weight, height and age) and stops if any
two records match; the all-races cohort passes this check with no duplicates. Results before this
correction are not reported.

---

## 3. Results

### 3.1 Participant characteristics

Mean age was 58.3 years. 1,367 women (48.5%) had normal BMD, 1,297 (46.0%) had low bone mass and 156
(5.5%) had osteoporosis. The proportion with osteopenia or worse differed by group: 58.1% of
non-Hispanic White, 30.9% of non-Hispanic Black, 53.7% of Mexican American, 51.4% of other Hispanic
and 70.0% of other or multiracial women.

**Table 1. Characteristics by bone status** (mean (SD) or %)

| Characteristic | Normal (n = 1,367) | Low bone mass (n = 1,297) | Osteoporosis (n = 156) |
|---|---|---|---|
| Age, years | 57.9 (4.4) | 58.7 (4.3) | 59.6 (3.9) |
| Weight, kg | 83.8 (17.9) | 70.0 (14.2) | 60.0 (13.4) |
| BMI, kg/m² | 32.0 (6.4) | 27.6 (5.5) | 24.2 (5.1) |
| Years since menopause | 11.7 (8.5) | 12.7 (8.3) | 14.8 (9.2) |
| Ever used estrogen | 33.3% | 34.6% | 26.5% |
| Ever smoked | 40.3% | 40.7% | 53.8% |
| Any prior fracture | 8.8% | 12.6% | 21.8% |
| Poverty income ratio | 2.8 (1.7) | 2.8 (1.7) | 2.3 (1.6) |
| Family history of osteoporosis | 16.4% | 22.2% | 27.7% |
| Diabetes | 19.4% | 14.1% | 10.3% |

Women with osteoporosis were on average 24 kg lighter than women with normal BMD. They had been
postmenopausal for longer, smoked more, had more prior fractures and more often had a family history
of osteoporosis.

### 3.2 Model performance

**Table 2. Discrimination by outcome**

|  | Osteopenia or worse | Osteoporosis |
|---|---|---|
| Cases / total | 1,453 / 2,820 (51.5%) | 156 / 2,820 (5.5%) |
| AUC range across algorithms (5-fold CV) | 0.742–0.758 (all 8) | 0.789–0.809 (5 classifiers) |
| Best single algorithm | Ridge regressor (T-score), 0.758 | Logistic regression, 0.809 |
| Nested CV AUC (primary) | 0.757 | 0.822 |
| OST, same women | 0.751 | 0.800 |
| Difference vs OST (95% CI) | +0.007 (−0.001 to +0.014) | +0.021 (+0.008 to +0.035) |
| Sensitivity / specificity, logistic regression (0.5 cut-off) | 71% / 65% | 73% / 73% |

- Discrimination was acceptable for both outcomes and higher for osteoporosis.
- All eight algorithms fell within 0.02 of each other. Logistic regression and the ridge T-score
  regressor were at or near the top. Random forest, LightGBM and XGBoost didn't improve on them.
- For osteopenia or worse the nested and leaderboard AUCs were the same (0.757), so the model
  selection step added no optimism. For osteoporosis the nested AUC (0.822) was above the best
  classifier (0.809) because T-score regressors, which are not on the classifier leaderboard, were
  chosen in every outer fold.
- **Comparison with OST.** OST, 0.2 × (weight − age), scored 0.751 and 0.800 in the same women. For
  osteoporosis the model was better by a small margin (+0.021, 95% CI +0.008 to +0.035). For
  osteopenia or worse the difference (+0.007, 95% CI −0.001 to +0.014) was not statistically separable
  from zero. The model beat body weight alone for both outcomes (+0.011 and +0.031).

### 3.3 Calibration

Out-of-fold predicted risks followed observed rates closely (Figure 1). The Brier score was 0.205
after calibration (0.206 before), against 0.250 for a constant prediction.

![Figure 1. Calibration of predicted risk for osteopenia or worse (out-of-fold).](../outputs/calibration_curve.png)

### 3.4 Clinical utility

**Table 3. DXA referral at different predicted-risk thresholds** (osteopenia or worse; 2,820 women,
1,453 cases)

| Refer if risk ≥ | DXAs ordered | Cases found (sensitivity) | Cases missed | PPV | DXAs avoided vs scanning all |
|---|---|---|---|---|---|
| 50% | 1,496 | 1,019 (70.1%) | 434 | 68.1% | 1,324 (47%) |
| 40% | 1,906 | 1,196 (82.3%) | 257 | 62.7% | 914 (32%) |
| 35% | 2,137 | 1,294 (89.1%) | 159 | 60.6% | 683 (24%) |
| 30% | 2,331 | 1,350 (92.9%) | 103 | 57.9% | 489 (17%) |
| Scan all | 2,820 | 1,453 (100%) | 0 | 51.5% | 0 |

- A 35% threshold would identify about 9 in 10 women with osteopenia or worse while avoiding about 1
  in 4 scans.
- Ranking women by the model and scanning the top half would find 991 cases, against about 727 for a
  random half.

### 3.5 Predictors of low bone density

**Table 4. Adjusted odds ratios, osteopenia or worse** (logistic regression with all predictors)

| Predictor | Unit | OR (95% CI) |
|---|---|---|
| Weight | per 10 kg | 0.47 (0.42–0.54) |
| Any prior fracture | yes vs no | 2.09 (1.60–2.76) |
| Family history of osteoporosis | yes vs no | 1.37 (1.07–1.74) |
| Age | per 5 years | 1.22 (1.10–1.35) |
| Years since menopause | per 5 years | 1.07 (1.02–1.13) |
| PHQ-9 depression score | per 5 points | 1.10 (1.00–1.20) |
| Parental hip fracture | yes vs no | 1.21 (0.90–1.62) |
| Ever used estrogen | yes vs no | 0.88 (0.73–1.05) |
| Oral steroid use | yes vs no | 1.14 (0.83–1.53) |
| Poverty income ratio | per 1 unit | 1.00 (0.95–1.06) |

Bold: 95% CI excludes 1. BMI is not shown: its OR above 1 (1.22 per 5 kg/m²) is a leftover from its
close correlation with weight (r = 0.93), not an independent risk.

![Figure 2. Adjusted odds ratios for osteopenia or worse (log scale).](../state_presentation/charts/forest.png)

- **Body weight was the dominant predictor.** Each additional 10 kg roughly halved the odds of
  osteopenia or worse.
- Removing weight and BMI together lowered the AUC from 0.758 to 0.590 (loss 0.166, 95% CI
  0.145–0.188).
- A model with age and weight alone reached 0.750, essentially OST's 0.751. The other 13 predictors
  added +0.008 (95% CI −0.000 to +0.015).
- Removing the menopause and hormone or lifestyle predictor groups had no measurable effect. Removing
  the history and family group (prior fracture, parental hip fracture, family history) cost 0.008 (95%
  CI 0.002–0.013).
- **Only physical activity added detectable signal, and the gain was very small:** +0.004 (95% CI
  +0.000 to +0.008; +0.001 to +0.009 for the minutes-based version). Dietary or supplement vitamin D
  and calcium, serum 25(OH)D, rheumatoid arthritis, depression and sleep changed the AUC by at most
  ±0.001.

**Sensitivity analyses:**

- Recoding diabetes didn't change the AUC (0.758 and 0.757).
- The model performed similarly with single-site outcomes: femoral neck 0.753, total hip 0.769.
- Adding race and ethnicity as predictors raised the AUC for osteopenia or worse to 0.768 and left
  osteoporosis unchanged (0.820) (Section 3.7).
- Random-forest leaf size (1–50) changed the AUC by about 0.01 (0.743–0.753).

### 3.6 Temporal validation

The training cycles (2005–2014) held 1,948 women, 990 with osteopenia or worse and 103 with
osteoporosis. The 2017–March 2020 test cycle held 872 women, 463 with osteopenia or worse and 53 with
osteoporosis.

**Table 5. Temporal validation: trained on 2005–2014, tested on 2017–March 2020**

|  | Osteopenia or worse | Osteoporosis |
|---|---|---|
| Cases / total in test cycle | 463 / 872 (53.1%) | 53 / 872 (6.1%) |
| Algorithm chosen on training cycles | Random-forest regressor (T-score) | Ridge regressor (T-score) |
| Test AUC, chosen algorithm | 0.733 | 0.805 |
| OST, test cycle | 0.753 | 0.782 |
| Difference vs OST (95% CI) | −0.020 (−0.035 to −0.004) | +0.024 (−0.006 to +0.051) |
| Test AUC, logistic regression | 0.762 | 0.802 |
| Range across all 8 algorithms | 0.733–0.762 | 0.779–0.806 |
| Nested CV AUC, all cycles (Table 2) | 0.757 | 0.822 |
| Mean predicted vs observed risk | 50.3% vs 53.1% | 5.1% vs 6.1% |
| Calibration slope | 1.01 | 0.90 |
| Brier score (constant prediction) | 0.198 (0.250) | 0.050 (0.057) |

- **For osteopenia or worse, the chosen algorithm did worse than OST on the later cycle.** The
  random-forest T-score regressor, chosen because it led on the training cycles, scored 0.733 against
  0.753 for OST (difference −0.020, 95% CI −0.035 to −0.004). Logistic regression scored 0.762, not
  separable from OST (+0.010, 95% CI −0.003 to +0.023).
- Every algorithm fell in a narrow band (0.733–0.762), so which one comes out on top is largely
  chance. As in Section 3.2, logistic regression was as good as the more complex models.
- **Calibration slopes were close to 1** (1.01 and 0.90), so the spread of predicted risks transferred
  without overfitting.
- **The baseline risk drifted slightly.** The proportion of women with osteopenia or worse rose across
  cycles (48%, 49%, 51%, 55% and 53%). The model trained on the earlier cycles under-predicted risk in
  2017–2020 by about 3 percentage points for osteopenia or worse and 1 point for osteoporosis. A
  single-intercept update would correct this.
- For osteoporosis, the chosen ridge regressor scored 0.805 against 0.782 for OST (+0.024, 95% CI
  −0.006 to +0.051): the same direction as the cross-validated gain, but not statistically separable
  on the smaller test set.
- The osteoporosis result rests on 53 test cases, so its uncertainty is wide.

### 3.7 Results by race and ethnicity

**Table 6. Discrimination within each race and ethnicity group** (model without race; pooled
out-of-fold predictions; AUC shown as model / OST)

| Group | n | Osteopenia or worse | AUC, osteopenia or worse | Osteoporosis cases | AUC, osteoporosis |
|---|---|---|---|---|---|
| Non-Hispanic White | 1,111 | 58.1% | 0.750 / 0.739 | 76 | 0.797 / 0.780 |
| Non-Hispanic Black | 660 | 30.9% | 0.764 / 0.768 | 18 | 0.936 / 0.924 |
| Mexican American | 441 | 53.7% | 0.702 / 0.692 | 16 | 0.825 / 0.797 |
| Other Hispanic | 315 | 51.4% | 0.754 / 0.744 | 17 | 0.785 / 0.746 |
| Other or multiracial | 293 | 70.0% | 0.715 / 0.738 | 29 | 0.729 / 0.705 |

- Bone density differed by group. Non-Hispanic Black women had the highest mean T-score (−0.44) and
  the lowest prevalence of osteopenia or worse; other or multiracial women, a group that includes
  Asian women, had the lowest mean T-score (−1.42) and the highest prevalence.
- One model trained on all women discriminated about as well as OST within every group: within 0.03
  for osteopenia or worse. The osteoporosis AUCs rest on 16–76 cases per group and are imprecise.
- **Race as a predictor (sensitivity analysis).** Adding race and ethnicity raised the overall AUC for
  osteopenia or worse from 0.757 to 0.768 (difference vs OST +0.017, 95% CI +0.007 to +0.026), because
  average bone density differs by group and OST cannot use that information. It did not change the
  osteoporosis AUC (0.820). The main model leaves race out, because race is a social category and
  race-based adjustments are being withdrawn from other clinical equations.

---

## 4. Discussion

### 4.1 Principal findings

Using information available at a primary-care visit, the model identified postmenopausal women aged
50–65 of all races with osteopenia or worse (AUC 0.757) and osteoporosis (AUC 0.822). Discrimination
was acceptable and predicted risks were well calibrated. Compared with OST in the same women, the
model was better for osteoporosis (+0.021) and comparable for osteopenia or worse (+0.007, not
statistically separable). A 35% risk threshold would capture about 89% of women with osteopenia or
worse while avoiding about one in four DXA scans. Trained on 2005–2014 and tested on 2017–2020, the
model kept its calibration, but for osteopenia or worse the selected algorithm scored below OST (0.733
vs 0.753).

Body weight was by far the strongest predictor, followed by prior fracture, family history and age.
Estrogen use and income, associated with low bone density in the earlier White-only analysis, were not
independently associated in the all-races cohort. Simple logistic regression performed as well as the
more complex algorithms, and the model performed similarly across race and ethnicity groups.

### 4.2 Comparison with previous studies

- **The performance matches comparable studies.** An independent NHANES analysis of postmenopausal
  women reported AUCs of 0.764 for a Bayesian network and 0.752 for logistic regression (Wu et al.,
  2023). In Korean postmenopausal women, survey-based models with 5-fold CV reached 0.65–0.74 (Shim et
  al., 2020). A 2026 systematic review of 21 studies in postmenopausal women reported a pooled AUC of
  0.77 (Huang et al., 2026), with ML and regression similar (0.74 and 0.75).
- **External validation typically lowers AUCs into this range.** An NHANES model of women aged 60 and
  over fell from 0.80 internally to 0.74 in a Chinese cohort (Tang et al., 2026). A nationwide Chinese
  screening model scored 0.750 and 0.744 in two external cohorts (Sun et al., 2026). On our temporal
  test, AUCs changed by only 0.00–0.02, which is expected because the population and measurement
  protocol stayed the same, but the algorithm chosen on the training cycles fell behind OST for
  osteopenia or worse. A temporal test is weaker than external validation, and a drop of 0.03–0.06 is
  still the realistic expectation for a new clinical setting.
- **Regression performed as well as ML**, as found by Xu et al. (2024) in NHANES and by Christodoulou
  et al. (2019) across 71 studies. A logistic-regression nomogram built on NHANES older adults reached
  an AUC of 0.795 with 11 variables (Wang J et al., 2026). This favours a transparent model that can
  be written as an equation or nomogram.
- **Comparison with OST.** OST is calculated from weight and age and has been validated in US and
  Dutch postmenopausal women (Geusens et al., 2002). Those two inputs carried most of the signal here,
  so the model's AUC was close to OST's in the same women: 0.822 vs 0.800 for osteoporosis, a small
  but statistically detectable gain, and 0.757 vs 0.751 for osteopenia or worse, which was not
  separable. Well-designed published studies report gains over OST of about +0.02 to +0.05; our
  osteoporosis gain is at the bottom of that range. The model's added value is in what OST doesn't
  provide:
  - a calibrated individual probability rather than a score
  - explicit referral thresholds
  - a framework that can take new predictors as they're validated
- **Why our AUCs are lower than some studies.** Studies reporting AUCs above 0.85 typically pool men
  and women, include older adults, use laboratory or imaging inputs, or define the outcome by
  self-reported diagnosis. This study used none of those, and we also audited for duplicate
  respondents. Without that audit, the AUC in our earlier White-only data was inflated by 0.07.

### 4.3 Clinical implications

In primary care, a woman's weight, age and a short history are enough to estimate her probability of
low bone density before deciding on DXA. Where no calculator is available, OST remains a reasonable
first step. The model's calibrated risk lets a clinic choose a threshold that suits its resources: a
lower threshold for high sensitivity, or a higher one to save scans. The results also suggest that
adding nutrition, supplement, sleep or mood questions to the clinic visit won't improve selection for
DXA, and physical activity adds very little.

The temporal result adds two practical points. First, the algorithm that looked best on earlier data
was not the best on later data, so a simple, stable model such as logistic regression is the safer
choice. Second, absolute risk drifted slightly. Before a clinic uses fixed probability thresholds such
as those in Table 3, the model's intercept should be updated to local prevalence. Thresholds defined
by the fraction of women referred (for example, "scan the top half") are not affected by this drift.

### 4.4 Strengths

- The outcome was DXA-measured BMD, not self-reported diagnosis.
- The population included all races and ethnicities and was restricted to the age group where
  screening decisions are hardest.
- Performance was reported within each race and ethnicity group.
- Nested cross-validation kept model selection separate from evaluation, and the comparison with OST
  was tested formally.
- Temporal validation on a held-out later cycle, with model choice made on the earlier cycles only.
- Calibration and referral analyses were reported alongside discrimination.
- Additional predictor sets were pre-specified, so null results are interpretable.
- A built-in duplicate-respondent audit.
- The predictor list was agreed with a specialist.
- The pipeline is fully reproducible from public data.

### 4.5 Limitations

1. **No external validation.** Temporal validation used a later NHANES cycle with the same sampling
   design and DXA protocol, so it tests stability over time, not transfer to a clinical population.
   The test cycle had 53 osteoporosis cases. We haven't established whether the rise in prevalence
   across cycles reflects a real population change or a change in measurement.
2. **Osteoporosis has limited power:** 156 cases, 9.75 events per predictor against a recommended 10.
   Within single race and ethnicity groups there are only 16–76 osteoporosis cases.
3. **Broad race and ethnicity groups:** "other or multiracial" combines Asian and multiracial women,
   and the NHANES categories may hide important differences. All T-scores use the White-female
   reference, as the ISCD recommends; race-specific references would change who is classed as having
   low bone density.
4. **NHANES survey weights were not applied.** Results describe this sample, not the US population.
5. **Cross-sectional design:** the model identifies current low BMD, not future fracture.
6. **Hip sites only;** the lumbar spine wasn't available in all cycles.
7. **Some predictors are self-reported** (prior fracture, steroid use, menopause timing) and may be
   misclassified. Falls history wasn't available.
8. **NHANES predictors are survey answers,** not primary-care records. Answers in a real clinic may
   differ.

---

## 5. Future work

The next phase would move the model from internal validation towards a tool that could be tested in
practice.

### 5.1 Validation

- **Temporal validation is done** (Section 3.6). The follow-up is to explain the rise in prevalence
  across cycles: check NHANES DXA documentation for changes in scanner, software or protocol, and test
  whether intercept recalibration on part of the 2017–2020 cycle fixes calibration-in-the-large.
- **External validation** in a clinical cohort with DXA, such as a health-system primary-care
  population, the Women's Health Initiative, or KNHANES. Expect a drop of about 0.03–0.06 in AUC.
- **Survey-weighted estimates** for a contiguous cycle set, so results can describe US women aged
  50–65.

### 5.2 Wider population

- **All races and ethnicities are now included** (this version). The next step is to calibrate and
  check the model separately in each group, with larger samples for the smaller groups.
- **Test alternatives to race as a predictor,** such as body composition or other clinical factors
  that explain group differences in bone density, and test race-specific T-score references as a
  sensitivity analysis.
- **Extend the age range** to 50–79 to cover the full screening population.

### 5.3 Better evaluation

- **Decision curve analysis** to show net benefit across thresholds.
- **Calibration slope and intercept** for the cross-validated model as well. Only the temporal test
  reports them so far.
- **SHAP plots** for overall and individual explanation.
- **A rule-out analysis** reporting NPV at a high-sensitivity threshold ("who can safely skip a
  scan"), as in the Chinese nationwide model (Sun et al., 2026).
- **Formal equivalence testing** against existing tools (OST, ORAI, OSIRIS, FRAX without BMD), using a
  margin agreed in advance with the specialist.

### 5.4 New predictors

- **Height loss** measured against a recorded earlier height, which was a strong item in the Hong Kong
  POST tool (Yang et al., 2023).
- **Falls history,** kyphosis, early or surgical menopause, and number of teeth lost.
- **Medication classes known to affect bone:** proton-pump inhibitors, aromatase inhibitors, thyroid
  hormone and anticonvulsants. An exploratory test of eight classes in the earlier White-only cohort
  found no reliable gain. *(Exploratory.)*
- **Routine primary-care labs** (creatinine, ALP, HbA1c) as an optional second tier for women who
  already have recent results.

### 5.5 Towards a usable tool

- **A nomogram or point score** derived from the logistic model for paper use.
- **A web calculator with public code,** following Zhang et al. (2026).
- **Fracture outcomes,** in a cohort with follow-up, to test whether women the model flags go on to
  fracture more often.
- **A pilot in a primary-care clinic,** comparing referral numbers and DXA yield with usual care.

---

## 6. Conclusions

A machine-learning model using only information available at a primary-care visit identified
postmenopausal women aged 50–65 of all races with osteopenia or osteoporosis, with acceptable
discrimination and good calibration, and performed similarly across race and ethnicity groups. It
outperformed the OST formula for osteoporosis and was comparable to it for osteopenia or worse, and on
a later survey cycle the selected model did not beat OST. Body weight and age carried most of the
predictive signal, and logistic regression was sufficient. With external validation and local
recalibration, the model could add calibrated probabilities and explicit referral thresholds to the
simple OST score when primary-care clinicians decide which younger postmenopausal women to refer for
DXA.

---

## References

1. US Preventive Services Task Force, Nicholson WK, Silverstein M, Wong JB, Chelmow D, Coker TR, et
al. Screening for osteoporosis to prevent fractures: US Preventive Services Task Force recommendation
statement. *JAMA*. 2025;333(6):498–508. doi:10.1001/jama.2024.27154

2. Zheng HW, Bui AAT, Ensrud KE, Wright NC, Manson JE, Watts NB, et al. Identifying younger
postmenopausal women with osteoporosis using USPSTF-recommended osteoporosis risk assessment tools.
*JAMA Netw Open*. 2025;8(3):e250626. doi:10.1001/jamanetworkopen.2025.0626

3. Wu Y, Chao J, Bao M, Zhang N, Wang L. Construction of predictive model for osteoporosis related
factors among postmenopausal women on the basis of logistic regression and Bayesian network. *Prev Med
Rep*. 2023;35:102378. doi:10.1016/j.pmedr.2023.102378

4. Shim JG, Kim DW, Ryu KH, Cho EA, Ahn JH, Kim JI, et al. Application of machine learning approaches
for osteoporosis risk prediction in postmenopausal women. *Arch Osteoporos*. 2020;15(1):169.
doi:10.1007/s11657-020-00802-8

5. Xu R, Chen Y, Yao Z, Wu W, Cui J, Wang R, et al. Application of machine learning algorithms to
identify people with low bone density. *Front Public Health*. 2024;12:1347219.
doi:10.3389/fpubh.2024.1347219

6. Tang T, Wang S, Cai S, Hu Y. Development and external validation of models to improve prediction of
osteoporosis in elderly women: interpretable machine learning. *Front Endocrinol*. 2026;16:1719698.
doi:10.3389/fendo.2025.1719698

7. Wang J, Shi Y, Chen S, Leng Z, Shang G, Shang C, et al. A nomogram with online dynamic calculator
for predicting osteoporosis: development and validation based on NHANES. *BMC Musculoskelet Disord*.
2026;27(1):565. doi:10.1186/s12891-026-09920-9

8. Huang X, Gan Y, Guo X, Li Y, Wang L, Qin J, et al. Performance of clinical prediction models for
identifying postmenopausal osteoporosis: a systematic review and meta-analysis. *BMC Musculoskelet
Disord*. 2026;27(1):77. doi:10.1186/s12891-025-09389-y

9. Sun Q, Yin X, Yu W, Zhao N, Chen L, Tang S, et al. Machine learning-based screening model for
osteoporosis in Chinese postmenopausal women: a nationwide study with prospective fracture validation.
*Osteoporos Int*. Published online 27 August 2026. doi:10.1007/s00198-026-08185-1

10. Yang Q, Cheng H, Qin J, Loke AY, Ngai FW, Chong KC, et al. A machine learning-based preclinical
osteoporosis screening tool (POST): model development and validation study. *JMIR Aging*.
2023;6:e46791. doi:10.2196/46791

11. Zhang Y, Li S, Mai P, Su Q, Gao M, Zeng K, et al. An online non-radiographic osteoporosis
prediction calculator constructed using interpretable machine learning. *BioData Mining*. 2026;19:11.
doi:10.1186/s13040-026-00520-w

12. Christodoulou E, Ma J, Collins GS, Steyerberg EW, Verbakel JY, Van Calster B. A systematic review
shows no performance benefit of machine learning over logistic regression for clinical prediction
models. *J Clin Epidemiol*. 2019;110:12–22. doi:10.1016/j.jclinepi.2019.02.004

13. Riley RD, Ensor J, Snell KIE, Harrell FE Jr, Martin GP, Reitsma JB, et al. Calculating the sample
size required for developing a clinical prediction model. *BMJ*. 2020;368:m441. doi:10.1136/bmj.m441

14. Collins GS, Moons KGM, Dhiman P, Riley RD, Beam AL, Van Calster B, et al. TRIPOD+AI statement:
updated guidance for reporting clinical prediction models that use regression or machine learning
methods. *BMJ*. 2024;385:e078378. doi:10.1136/bmj-2023-078378

15. Looker AC, Wahner HW, Dunn WL, Calvo MS, Harris TB, Heyse SP, et al. Updated data on proximal
femur bone mineral levels of US adults. *Osteoporos Int*. 1998;8(5):468–489. doi:10.1007/s001980050093

16. Geusens P, Hochberg MC, van der Voort DJ, Pols H, van der Klift M, Siris E, et al. Performance of
risk indices for identifying low bone density in postmenopausal women. *Mayo Clin Proc*.
2002;77(7):629–637. doi:10.4065/77.7.629
