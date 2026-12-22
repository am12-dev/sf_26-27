"""Deep-dive study guide (Word): every step, calculation, model and result, plus a Q&A bank.

All numbers come from outputs/*.csv and outputs/run_log.txt of the current run.
"""
import os
from docgen import new_document, render, toc

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(HERE, 'charts')
OUT = os.path.join(os.path.dirname(HERE), 'outputs')

d = new_document('Project Deep Dive: Study Guide',
                 'Early identification of low bone density without a DXA scan, using NHANES. '
                 'Everything you need to explain the project and answer judges\u2019 questions.')
toc(d)
d.add_page_break()

B = []
A = B.append

# ---------------------------------------------------------------------------------------------
A(('h1', '1. The project in one page'))
A(('h2', '30-second version'))
A(('callout', 'Women aged 50\u201364 aren\u2019t routinely given bone-density scans, so many with low bone density go unnoticed '
             'until they break a bone. I asked whether information a doctor already collects at an ordinary visit could flag '
             'them instead. Using national CDC survey data on 2,820 postmenopausal women of all races who also had hip scans, I trained and '
             'honestly tested eight machine-learning models. They reached an AUC of 0.757 for osteopenia or worse and 0.822 for '
             'osteoporosis, with well-calibrated probabilities. They beat the simple OST formula, 0.2 \u00d7 (weight \u2212 age), for osteoporosis and were comparable to it for osteopenia or worse: '
             'a small but real gain for osteoporosis (+0.021), none detectable for osteopenia or worse, and the edge did not hold on the newest '
             'survey years. Weight and age carry almost all the signal. Along the way I found that 176 women had been counted twice, '
             'which had inflated my early accuracy by 0.07.'))
A(('h2', 'Two-minute version: the story arc'))
A(('n', [
    '**Problem.** Osteoporosis is silent until a fracture. U.S. routine DXA screening starts at 65; under 65, women are scanned only if a doctor judges them at risk, and the tools for that judgement are weak in this age group (AUC 0.63\u20130.66 in the Women\u2019s Health Initiative).',
    '**Question.** Can ML on primary-care-available information identify low bone density in postmenopausal women aged 50\u201365, and does it beat OST?',
    '**Data.** NHANES, five cycles 2005\u2013March 2020, 56,769 people \u2192 2,820 postmenopausal women of all races aged 50\u201365 with a hip DXA (the project began with 1,111 non-Hispanic White women; those results are kept as a comparison).',
    '**Outcome.** T-score from the hip scan (lower of femoral neck and total hip). Two targets: T \u2264 \u22121.0 (1,453 women, 51.5%) and T \u2264 \u22122.5 (156 women, 5.5%).',
    '**Inputs.** 15 specialist-chosen predictors, no imaging and no labs.',
    '**Methods.** Eight models (5 classifiers, 3 T-score regressors); 5-fold CV; nested CV for an unbiased estimate; paired bootstrap CIs vs OST; temporal validation (train 2005\u20132014, test 2017\u20132020); calibration and DXA-referral analysis; pre-specified add-on tests.',
    '**Results.** Nested AUC 0.757 / 0.822; OST 0.751 / 0.800. Osteopenia+ gain +0.007 (not separable); osteoporosis gain +0.021 (beats OST). Within 0.03 of OST in every race group. Weight dominates (OR 0.47 per 10 kg). Calibrated (Brier 0.205). Temporal test 0.733 / 0.805 \u2014 for osteopenia+ the train-selected model trailed OST. Add-ons: only physical activity, +0.004.',
    '**Integrity.** A duplicate-record leak had inflated AUC by 0.073; fixed and guarded by an automatic fingerprint check.',
    '**Conclusion.** A visit-based model works across all races, beats the guideline tool for osteoporosis and matches it for osteopenia or worse; weight and age are the signal; audit your data.',
]))

# ---------------------------------------------------------------------------------------------
A(('h1', '2. Medical background you should know'))
A(('h2', '2.1 Bone, bone density and osteoporosis'))
A(('b', [
    'Bone is living tissue that is constantly broken down (by **osteoclasts**) and rebuilt (by **osteoblasts**). This is called remodelling.',
    'People reach **peak bone mass** around age 25\u201330. After that, breakdown slowly outpaces building.',
    '**Estrogen** restrains osteoclasts. At menopause estrogen falls sharply, and women lose bone fastest in the first 5\u201310 years after menopause. That is why postmenopausal women are the main risk group.',
    '**Osteoporosis** = low bone mass plus deteriorated bone micro-architecture, causing fragile bones. It has no symptoms until a **fragility fracture** (a break from a fall from standing height or less), most often hip, spine (vertebral compression) or wrist.',
    'Hip fractures are especially serious in older adults: they often mean surgery, loss of independence, and higher risk of death in the following year.',
    'It is treatable: calcium and vitamin D, weight-bearing exercise, fall prevention, and medicines (bisphosphonates such as alendronate, denosumab, and others). That is why finding it early matters.',
]))
A(('h2', '2.2 DXA and the T-score'))
A(('b', [
    '**DXA** (dual-energy X-ray absorptiometry) sends two low-dose X-ray beams through the hip or spine. Bone absorbs them differently from soft tissue, which lets the machine calculate **bone mineral density (BMD)** in g/cm\u00b2. Radiation is very low (less than a chest X-ray).',
    '**T-score** = (patient BMD \u2212 mean BMD of healthy young adults) \u00f7 SD of young adults. It counts how many standard deviations you are below peak bone mass.',
    '**Z-score** compares to people of the same age and sex instead; it is used for children and premenopausal adults, not for diagnosing postmenopausal osteoporosis.',
    '**WHO categories**: normal T > \u22121.0; low bone mass (osteopenia) \u22122.5 < T \u2264 \u22121.0; osteoporosis T \u2264 \u22122.5.',
    'Sites: femoral neck and total hip (both in NHANES), and lumbar spine (not in all NHANES cycles). Clinically the **lowest** site T-score is used for diagnosis.',
]))
A(('h2', '2.3 Screening guidelines and existing tools'))
A(('b', [
    '**USPSTF 2025** (JAMA 2025;333:498\u2013508): screen all women 65+. For postmenopausal women under 65, screen those at increased risk, identified first with a clinical risk assessment tool.',
    '**OST** (Osteoporosis Self-assessment Tool) = 0.2 \u00d7 (weight kg \u2212 age). Lower = higher risk. Two inputs. Validated in U.S. and Dutch postmenopausal women (Geusens 2002). A commonly used cutoff in U.S. women is < 2.',
    '**ORAI** (age, weight, estrogen use), **OSIRIS** (age, weight, hormone therapy, prior fracture), **SCORE** (race, rheumatoid arthritis, fracture history, age, estrogen, weight) are other simple scores.',
    '**FRAX** (WHO) predicts 10-year probability of major osteoporotic and hip fracture from age, sex, BMI, prior fracture, parental hip fracture, smoking, steroids, RA, secondary osteoporosis, alcohol \u2265 3 units/day, and optional BMD. Note how many of my predictors overlap with FRAX.',
    'Zheng et al. (JAMA Netw Open 2025), Women\u2019s Health Initiative women 50\u201364: these tools had AUCs of roughly 0.63\u20130.66 for osteoporosis at any site. That weak performance is the motivation for my project.',
]))

# ---------------------------------------------------------------------------------------------
A(('h1', '3. The data: NHANES'))
A(('b', [
    '**NHANES** (National Health and Nutrition Examination Survey) is run by the CDC\u2019s National Center for Health Statistics. Each 2-year cycle samples about 10,000 people with a complex multistage design; participants have a home interview and then an exam in a **Mobile Examination Center** (body measurements, DXA in some cycles, blood draw).',
    'Data are public and de-identified. Each person has an ID called **SEQN**. Each topic is a separate file (a \u201cmodule\u201d), joined on SEQN.',
    '**Cycles used**: 2005\u201306 (suffix D), 2007\u201308 (E), 2009\u201310 (F), 2013\u201314 (H), 2017\u2013March 2020 (prefix P_). These are the cycles with femur DXA in my data. 2011\u201312 had no femur DXA. 2015\u201316 and 2021\u201323 files exist in the repo but were not included by design.',
    '**2017\u20132020 special case**: COVID stopped fieldwork in March 2020. The CDC combined the partial 2019\u201320 sample with the complete 2017\u201318 cycle into the P_ files, with new SEQNs. So the separate 2017\u201318 files must NOT be loaded too (section 9).',
    'Women per cycle in the final cohort: 337, 539, 525, 547, 872.',
]))
A(('h2', '3.1 Modules and the variables taken from each'))
A(('table', [
    ['Module', 'What it is', 'Used for'],
    ['DEMO', 'Demographics', 'Sex, race/ethnicity, age (RIDAGEYR), income-to-poverty ratio (INDFMPIR)'],
    ['BMX', 'Body measures (measured)', 'Weight (BMXWT), height, BMI (BMXBMI)'],
    ['DXXFEM', 'Femur DXA', 'Femoral neck BMD (DXXNKBMD), total hip BMD (DXXOFBMD) \u2014 outcome only'],
    ['RHQ', 'Reproductive health', 'Period in past 12 months (RHQ031), age at last period (RHQ060), ever used female hormones (RHQ540)'],
    ['OSQ', 'Osteoporosis questionnaire', 'Ever broken hip/wrist/spine (OSQ010A\u2013C), daily prednisone/cortisone (OSQ130), parent with osteoporosis (OSQ150), mother/father broke hip (OSQ170/OSQ200)'],
    ['DIQ', 'Diabetes', 'Doctor told you have diabetes (DIQ010: yes / no / borderline)'],
    ['SMQ', 'Smoking', 'Smoked at least 100 cigarettes in life (SMQ020)'],
    ['ALQ', 'Alcohol', 'Drinking in past 12 months (ALQ101/ALQ111), lifetime (ALQ110), drinks per drinking day (ALQ130)'],
    ['DPQ', 'Depression screener', 'PHQ-9 items DPQ010\u2013DPQ090'],
    ['SLQ', 'Sleep', 'Usual sleep hours (SLD010H older cycles; SLD012 newer)'],
    ['MCQ', 'Medical conditions', 'Arthritis and type (for the RA arm)'],
    ['DR1TOT/DR2TOT, DSQTOT', 'Diet recalls, supplements', 'Calcium and vitamin D intake (arm C)'],
    ['VID', 'Vitamin D lab', 'Serum 25(OH)D (arm D)'],
    ['PAQ', 'Physical activity', 'GPAQ activity domains, sitting minutes (arms I/I2)'],
], [1.3, 1.6, 3.6]))
A(('h2', '3.2 Data-cleaning problems I had to solve'))
A(('b', [
    '**Two formats.** The 2005\u20132014 CSVs were exported with text labels (\u201cFemale\u201d, \u201cYes\u201d), while the P_ files use numeric codes (2, 1). One decoder handles both forms for every variable.',
    '**Per-variable missing codes.** NHANES uses codes like 7/9, 77/99, 777/999 for \u201crefused\u201d and \u201cdon\u2019t know\u201d \u2014 but the same number can be valid elsewhere (99 minutes of sitting is real; 9 hours of sleep is real). So each variable has its own list of missing codes and a plausibility range (e.g., weight 25\u2013250 kg). A single global list would have deleted real data.',
    '**Tiny numbers that mean zero.** Some P_ files store zero as 5.4 \u00d7 10\u207b\u2077\u2079 (a \u201cdenormal\u201d float). Anything below 10\u207b\u00b3\u2070 is set to 0, otherwise sums like the PHQ-9 come out wrong.',
    '**Explicit file list.** A wildcard file search would miss P_OSQ.csv (doesn\u2019t match OSQ_*.csv) and silently drop all 872 women of the newest cycle, so every file is named explicitly.',
]))

# ---------------------------------------------------------------------------------------------
A(('h2', '3.3 From raw files to one analysis table (slide 5)'))
A(('p', 'NHANES doesn\u2019t come as one spreadsheet. This is how the raw CDC files became the table the models use:'))
A(('n', [
    '**Download.** 14 modules per cycle \u00d7 5 cycles = 70 public CSV files. File names follow the CDC pattern: a letter suffix for 2005\u20132014 (DEMO_D, DEMO_E, DEMO_F, DEMO_H) and a P_ prefix for 2017\u2013March 2020 (P_DEMO). The code builds each name exactly.',
    '**Keep.** 77 named columns (listed per module in `MODULE_COLS`). Nothing is taken by wildcard, so an unexpected column can\u2019t slip in.',
    '**Decode.** One shared decoder turns each column into clean numbers: text labels or codes become values (\u201cYes\u201d/1 \u2192 1, \u201cNo\u201d/2 \u2192 0); that variable\u2019s own refused / don\u2019t-know codes become missing; values outside a plausibility window become missing (e.g. age at last period 20\u201370, drinks per day 1\u201330, sleep 2\u201314 h); denormal floats become 0.',
    '**Join and stack.** Within each cycle every module is left-joined to DEMO on SEQN (the respondent ID), so everyone in the demographics file stays even if they skipped a module. The five cycles are then stacked: **56,769 rows**.',
    '**Derive.** Build the 15 predictors and the T-score (section 5). An allow-list (`FEATURE_GROUPS`) names every model input; a deny-list assertion (`BMD_DENYLIST`) stops the program if any scan column appears among them.',
]))
A(('table', [
    ['NHANES code(s)', 'What it records', 'Becomes'],
    ['RIDAGEYR, INDFMPIR', 'Age; family income \u00f7 poverty line', 'Age; income-to-poverty ratio'],
    ['BMXWT, BMXBMI', 'Measured weight and BMI', 'Weight; BMI'],
    ['RHQ060', 'Age at last period', 'Years since menopause = age \u2212 RHQ060'],
    ['RHQ540', 'Ever used female hormones', 'Ever used estrogen'],
    ['OSQ010A / B / C', 'Ever broke hip / spine / wrist', 'Any prior fracture (yes if any of the three)'],
    ['OSQ130 \u00b7 OSQ150 \u00b7 OSQ170 / OSQ200', 'Daily steroids; parent told osteoporosis; mother / father broke hip', 'Steroid use; family history; parental hip fracture (either parent)'],
    ['DIQ010', 'Doctor said diabetes (yes / no / borderline)', 'Diabetes (borderline = no)'],
    ['SMQ020', '100+ cigarettes in life', 'Ever smoked'],
    ['ALQ101 / ALQ111 + ALQ130', 'Drank in past 12 months; drinks per day', 'Alcohol none / < 3 / 3+ (non-drinkers set to 0)'],
    ['DPQ010\u2013DPQ090', 'Nine depression questions (0\u20133 each)', 'PHQ-9 sum, 0\u201327 (needs \u2265 5 answered)'],
    ['SLD012 / SLD010H', 'Usual sleep hours (newer / older cycles)', 'Sleep hours'],
    ['DXXNKBMD, DXXOFBMD', 'Femoral-neck and total-hip BMD', 'T-score \u2192 outcome only, never an input'],
], [1.9, 2.3, 2.3]))
A(('p', '**Why this matters to judges:** most of the project\u2019s effort went into building and checking this table. Every coding decision is explicit and every count is asserted, which is also how the duplicate-record problem (section 9) was caught.'))

A(('h1', '4. Building the cohort, step by step'))
A(('table', [
    ['Step', 'Remaining', 'Why'],
    ['All respondents, 5 cycles', '56,769', 'Starting point'],
    ['Female', '28,644', 'Osteoporosis screening question is about women'],
    ['Aged 50\u201365', '4,317', 'The screening-gap age group (all races)'],
    ['Femoral-neck DXA result', '3,318', 'Needed for the outcome (asserted in code)'],
    ['Excluded: period in past 12 months', '\u2212357', 'Still cycling: median age 52, mean T \u22120.29 (much denser bone)'],
    ['Excluded: menopause status unknown', '\u2212141', 'Cannot be classified (NOT the same as premenopausal)'],
    ['Analysis cohort', '2,820', 'Postmenopausal women of all races (asserted in code)'],
], [2.4, 1.0, 3.1]))
A(('p', '**Why exclude still-cycling women?** The specialist ruled the study should be about postmenopausal women. Also, still-cycling women are younger with denser bone; leaving them in would give the model an easy shortcut (age \u2192 premenopausal \u2192 normal bone) and flatter the AUC. The data show this cost almost nothing in AUC (section 9).'))
A(('p', '**Why are cohort sizes \u201casserted\u201d?** The code stops with an error if the counts are not exactly 3,318 and 2,820 (and 357 / 141). That way, if the data ever change, the program can\u2019t silently produce different results. A single setting (`RACE_FILTER`) switches back to the original White-only cohort, with its own asserted counts (1,308 / 1,111).'))
A(('table', [
    ['Group', 'Women', 'Osteopenia+ (%)', 'Osteoporosis (%)', 'Mean T', 'Mean weight (kg)'],
    ['NH White', '1,111', '645 (58.1)', '76 (6.8)', '\u22121.14', '76.5'],
    ['NH Black', '660', '204 (30.9)', '18 (2.7)', '\u22120.44', '83.8'],
    ['Mexican American', '441', '237 (53.7)', '16 (3.6)', '\u22120.98', '73.8'],
    ['Other Hispanic', '315', '162 (51.4)', '17 (5.4)', '\u22120.99', '72.8'],
    ['Other / multiracial', '293', '205 (70.0)', '29 (9.9)', '\u22121.42', '64.5'],
    ['All', '2,820', '1,453 (51.5)', '156 (5.5)', '\u22120.96', '76.1'],
], [1.6, 0.7, 1.2, 1.2, 0.7, 1.1]))
A(('p', '**Why widen to all races?** A screening tool has to work for every patient in a clinic. The T-score reference is the same for everyone (ISCD recommends the young White female NHANES III reference for women of all races in the U.S.), so the outcome means the same thing in every group. \u201cOther / multiracial\u201d is the NHANES category that includes Asian women in these files.'))

# ---------------------------------------------------------------------------------------------
A(('h1', '5. The outcome: computing the T-score'))
A(('p', 'Reference values are from NHANES III young (20\u201329) non-Hispanic White women (Looker et al., 1998), used for women of every race as ISCD recommends:'))
A(('table', [['Site', 'Young-adult mean BMD (g/cm\u00b2)', 'SD'],
             ['Femoral neck', '0.858', '0.120'], ['Total hip', '0.942', '0.122']], [2, 2.6, 1]))
A(('h3', 'Worked example'))
A(('callout', ['A woman has femoral-neck BMD 0.700 and total-hip BMD 0.800 g/cm\u00b2.',
               'Femoral neck: (0.700 \u2212 0.858) \u00f7 0.120 = \u22120.158 \u00f7 0.120 = **\u22121.32**',
               'Total hip: (0.800 \u2212 0.942) \u00f7 0.122 = \u22120.142 \u00f7 0.122 = **\u22121.16**',
               'Her T-score = the lower = **\u22121.32** \u2192 osteopenia (low bone mass). Osteopenia-or-worse label = 1; osteoporosis label = 0.']))
A(('b', [
    'T-scores are rounded to 3 decimals before thresholding so that floating-point noise can\u2019t flip a woman sitting exactly at \u22121.000.',
    'Results: 1,367 normal (48.5%), 1,297 low bone mass (46.0%), 156 osteoporosis (5.5%). Osteopenia or worse = 1,297 + 156 = **1,453 (51.5%)**.',
    'Using the lowest of two sites is the WHO/ISCD diagnostic convention. As a sensitivity check, single-site outcomes gave AUC 0.753 (femoral neck) and 0.769 (total hip).',
]))

# ---------------------------------------------------------------------------------------------
A(('h1', '6. The predictors'))
A(('p', 'Fifteen predictors (16 columns, because alcohol has three categories), agreed with an osteoporosis specialist before modelling. '
        'Values below are from Table 1: mean (SD) or %, for normal / low bone mass / osteoporosis.'))
A(('table', [
    ['Predictor', 'NHANES source and coding', 'Why it matters clinically', 'Normal / Low / OP', 'Missing'],
    ['Age', 'RIDAGEYR, years', 'Bone loss continues every year after menopause', '57.9 / 58.7 / 59.6', '0%'],
    ['Weight', 'BMXWT, measured kg', 'Mechanical loading; fat makes estrogen after menopause', '83.8 / 70.0 / 60.0 kg', '0.2%'],
    ['BMI', 'BMXBMI, kg/m\u00b2', 'Low BMI is a FRAX risk factor', '32.0 / 27.6 / 24.2', '0.2%'],
    ['Income-to-poverty ratio', 'INDFMPIR, 0\u20135 (capped)', 'Proxy for nutrition, care access, lifestyle', '2.8 / 2.8 / 2.3', '10.0%'],
    ['Years since menopause', 'age \u2212 age at last period (RHQ060)', 'Longer estrogen deficiency \u2192 more bone loss', '11.7 / 12.7 / 14.8', '2.3%'],
    ['Ever used estrogen', 'RHQ540, ever used female hormones', 'Hormone therapy slows postmenopausal bone loss', '33.3 / 34.6 / 26.5%', '0.7%'],
    ['Diabetes', 'DIQ010; borderline = no', 'Type 2: higher BMD but more fractures (paradox)', '19.4 / 14.1 / 10.3%', '0.1%'],
    ['Any prior fracture', 'OSQ010A/B/C: ever broke hip, wrist or spine', 'Strongest clinical sign of fragile bone', '8.8 / 12.6 / 21.8%', '0.1%'],
    ['Oral steroid use', 'OSQ130, daily prednisone/cortisone', 'Glucocorticoids suppress bone formation', '7.3 / 7.7 / 9.0%', '0.6%'],
    ['Parental hip fracture', 'OSQ170 or OSQ200', 'Heritability of bone strength (FRAX factor)', '9.7 / 12.6 / 12.3%', '5.6%'],
    ['Family history of osteoporosis', 'OSQ150, parent told osteoporosis', 'Genetic contribution to peak bone mass', '16.4 / 22.2 / 27.7%', '4.9%'],
    ['Ever smoked', 'SMQ020, \u2265 100 cigarettes in life', 'Toxic to osteoblasts; lowers estrogen', '40.3 / 40.7 / 53.8%', '0%'],
    ['Alcohol (none / <3 / 3+)', 'ALQ101/111/110 + ALQ130 drinks per drinking day; <3 is reference', 'Heavy drinking harms bone (FRAX: \u2265 3 units/day)', 'none 28.0/30.1/45.4%; 3+ 12.3/11.6/10.9%', '14.6%'],
    ['PHQ-9 depression score', 'Sum of DPQ010\u2013090 (0\u201327); needs \u2265 5 items', 'Depression and antidepressants linked to bone loss', '4.0 / 3.9 / 4.6', '0.2%'],
    ['Sleep hours', 'SLD010H / SLD012', 'Short sleep linked with lower BMD in some studies', '6.9 / 7.0 / 7.0', '0.5%'],
], [1.2, 1.6, 1.7, 1.3, 0.6]))
A(('b', [
    '**Alcohol subtlety**: a woman who doesn\u2019t currently drink has a blank for drinks per day, and her true answer is zero, not missing. The code uses the current-drinking question to set those to 0. Treating them as missing mislabelled 62 women in the original White-only cohort.',
    '**Missing data**: see section 6.1.',
    '**Variables deliberately excluded**: anything from the DXA scan (deny-list check); age at menopause (because age = age at menopause + years since menopause exactly, so it would be redundant); menopause type (specialist ruling); physical activity in the main model (a whole cycle had no data); race/ethnicity in the headline model (tested separately, section 14).',
    '**Allow-list design**: the code names every variable allowed into a model. A new column can\u2019t sneak in, which is the main defence against accidentally leaking the outcome.',
]))

A(('h2', '6.1 Handling missing answers (slide 9)'))
A(('p', 'Only **3.4%** of all predictor values were missing, but 883 of 2,820 women (31.3%) had at least one gap; 1,937 (68.7%) had none.'))
A(('table', [
    ['Predictor', 'Missing', 'Predictor', 'Missing'],
    ['Alcohol', '14.6%', 'Steroid use', '0.6%'],
    ['Income-to-poverty ratio', '10.0%', 'Sleep hours', '0.5%'],
    ['Parental hip fracture', '5.6%', 'Weight / BMI / PHQ-9', '0.2%'],
    ['Family history', '4.9%', 'Prior fracture / diabetes', '0.1%'],
    ['Years since menopause', '2.3%', 'Age / ever smoked', '0%'],
    ['Ever used estrogen', '0.7%', '', ''],
], [2.0, 0.8, 2.0, 0.8]))
A(('n', [
    '**Recode first.** Refused, don\u2019t know and impossible values become blank, using each question\u2019s own codes (section 3.2).',
    '**Separate real zeros from gaps.** 925 women who did not drink in the past year have no \u201cdrinks per day\u201d answer; their true value is 0, so it is set to 0. Imputing them would have given non-drinkers the median of about 2 drinks a day.',
    '**Fill the rest with the median, inside each fold.** The scikit-learn pipeline (impute \u2192 scale \u2192 model) learns the median from the training women only and applies it to the test women, in every cross-validation fold. Computing it on all 2,820 first would leak a little information from test to training. Median rather than mean because income and drinks are skewed. For yes/no variables the median is the most common answer; for alcohol it is the < 3/day reference group.',
    '**Keep everyone.** Women with any gap had more low bone density (osteopenia+ 55.4% vs 49.8%; osteoporosis 8.0% vs 4.4%). Complete-case analysis would keep only 85 of 156 osteoporosis cases (losing 45%) and would bias the sample.',
]))
A(('b', [
    '**Who is missing.** Alcohol: 23% missing in 2017\u20132020 vs 9\u201312% in earlier cycles. Income: about 18\u201321% missing in Hispanic and Black women vs about 5% in White women. So dropping incomplete records would also skew the race mix.',
    '**Check that filling didn\u2019t create the result** (exploratory, logistic regression, 5-fold CV): osteopenia+ AUC 0.750 on the 1,937 complete records (964 cases) vs 0.756 with imputation; OST 0.752 vs 0.751. Osteoporosis 0.788 (only 85 cases) vs 0.807. The model-vs-OST picture for osteopenia+ is the same either way.',
    '**Never imputed: physical activity.** It is missing for everyone in 2005\u201306 (different questionnaire), so filling it would invent a whole cycle. It is tested only as a pre-specified add-on on the 2,459 women who have it.',
    '**Is the data \u201cmissing at random\u201d?** Not entirely: gaps are linked to outcome, cycle and group. That is the reason to keep and impute rather than drop. **Multiple imputation** (filling each gap several times to reflect uncertainty) is the more advanced option and is on the future-work list; with 3.4% missing and the complete-case check agreeing, it is unlikely to change the conclusion.',
]))

# ---------------------------------------------------------------------------------------------
A(('h1', '7. How each model works'))
A(('p', 'All eight models are wrapped in the same pipeline: **median imputation \u2192 standard scaling (mean 0, SD 1) \u2192 model**. '
        'The pipeline is fitted on training data only, inside every fold, so the test women never influence anything. '
        'Random seed 42 throughout, so results reproduce exactly.'))
A(('h2', '7.1 Logistic regression (L2)'))
A(('b', [
    'Computes a weighted sum: z = b\u2080 + b\u2081\u00b7age + b\u2082\u00b7weight + \u2026  Then probability = 1 \u00f7 (1 + e\u207b\u1dbb). That S-shaped curve squeezes any number into 0\u20131.',
    'Training finds the weights that make the observed outcomes most likely (maximum likelihood). **L2 regularisation** adds a penalty on large weights, which reduces overfitting.',
    'Each weight converts to an **odds ratio**: OR = e^(b \u00d7 unit). Example: weight coefficient per kg \u2248 \u22120.075 \u2192 per 10 kg, e^(\u22120.75) \u2248 0.47.',
    'Strengths: transparent, can be written as an equation or nomogram, works well with small data. It tied for best here.',
]))
A(('h2', '7.2 Elastic-net logistic regression'))
A(('b', ['Same as logistic regression but the penalty mixes L1 (which can push weak coefficients exactly to zero \u2014 automatic variable selection) and L2 (l1_ratio 0.5). Scored 0.757 / 0.809, the same as plain logistic regression.']))
A(('h2', '7.3 Random forest'))
A(('b', [
    'A **decision tree** asks a series of yes/no questions (\u201cweight < 68 kg?\u201d, \u201cage > 60?\u201d) and ends in a leaf with a prediction. One tree is unstable.',
    'A **random forest** grows 500 trees, each on a bootstrap resample of the women (sampling with replacement) and considering a random subset of variables at each split, then averages their votes. Averaging many decorrelated trees reduces variance.',
    '**Out-of-bag (OOB)**: each tree never sees ~37% of women; scoring each woman with only those trees gives an honest internal estimate (0.741 for osteopenia+). Training AUC is 1.000 by design (trees memorise their own rows; even on shuffled labels it reaches 0.997), so the train\u2013test gap is NOT a sign of a bad model here.',
    'Leaf size: the pipeline default is min_samples_leaf = 1; AUC varied by about 0.01 across leaf sizes 1\u201350 (0.743\u20130.753), and in the all-races cohort nested CV preferred larger leaves (10\u201320). The choice barely matters.',
    'For osteoporosis, OOB was withheld: with balanced weights, rare cases get sampled into almost every tree, so only 6% ever land out-of-bag \u2014 too few to score honestly.',
]))
A(('h2', '7.4 Gradient boosting: LightGBM and XGBoost'))
A(('b', [
    'Builds trees **one after another**: each new small tree is fitted to the errors (gradients) of the ensemble so far, and added with a small learning rate.',
    'Settings: 150 trees, depth 2 (each tree can capture at most a 2-way interaction), strong L2 penalty (reg_lambda 50), minimum leaf sizes. Kept deliberately weak because a few thousand women is still small and boosting overfits easily.',
    'Scored 0.755 (LightGBM) and 0.752 (XGBoost) for osteopenia+ \u2014 no better than logistic regression (0.757), consistent with little non-linear signal to find.',
]))
A(('h2', '7.5 The three T-score regressors'))
A(('b', [
    'Instead of learning yes/no, they predict the continuous T-score (ridge regression with built-in cross-validated penalty; random-forest regressor; LightGBM regressor). Lower predicted T-score = higher risk.',
    'Why: turning a continuous number into yes/no throws information away. A woman at T = \u22122.4 and one at +0.5 are both \u201cno\u201d for osteoporosis but very different. One regressor serves both cut-offs.',
    'Ridge \u2192 T-score was the best osteopenia+ model in 5-fold CV (0.758) and won 4 of 5 nested folds for osteoporosis.',
]))
A(('h2', '7.6 Handling the rare outcome'))
A(('b', ['Only 5.5% have osteoporosis. With **balanced class weights**, each case counts more during training (weight \u2248 non-cases \u00f7 cases), so the model doesn\u2019t just predict \u201cno\u201d for everyone. XGBoost uses the equivalent scale_pos_weight.',
         'Because weighting shifts probabilities upward, the calibration analyses use either a calibrated model or an unweighted logistic regression.']))

# ---------------------------------------------------------------------------------------------
A(('h1', '8. How performance was measured'))
A(('h2', '8.1 Sensitivity, specificity, PPV, NPV'))
A(('table', [['', 'Truly low BMD', 'Truly normal'],
             ['Model says high risk', 'True positive (TP)', 'False positive (FP)'],
             ['Model says low risk', 'False negative (FN)', 'True negative (TN)']], [2, 2, 2]))
A(('b', ['**Sensitivity** = TP \u00f7 (TP + FN): share of real cases caught.',
         '**Specificity** = TN \u00f7 (TN + FP): share of healthy women correctly cleared.',
         '**PPV** = TP \u00f7 (TP + FP): of women sent for a scan, the share who really have low BMD.',
         '**NPV** = TN \u00f7 (TN + FN): of women not sent, the share truly normal.',
         'Example (logistic regression, osteopenia+, 0.5 cutoff): TP 1,035, FN 418, TN 887, FP 480 \u2192 sensitivity 1,035/1,453 = 71%, specificity 887/1,367 = 65%.']))
A(('h2', '8.2 ROC curve and AUC'))
A(('b', [
    'Lower the referral threshold step by step and plot sensitivity (y) against 1 \u2212 specificity (x). That is the ROC curve. The **area under it (AUC)** summarises all thresholds at once.',
    '**Meaning**: AUC = the probability that a randomly chosen woman with low BMD gets a higher risk score than a randomly chosen woman without it. 0.5 = coin flip, 1.0 = perfect.',
    'Mini example: cases scored 0.9 and 0.6; non-cases 0.7 and 0.2. Of the 4 case/non-case pairs, the case ranks higher in 3 (0.9>0.7, 0.9>0.2, 0.6>0.2), lower in 1 (0.6<0.7) \u2192 AUC = 3/4 = 0.75.',
    'Rough guide: 0.7\u20130.8 acceptable, 0.8\u20130.9 excellent. AUC only uses ranking, so it says nothing about whether probabilities are correct \u2014 that is calibration.',
]))
A(('h2', '8.3 Cross-validation'))
A(('b', ['**Stratified 5-fold**: split the 2,820 women into 5 groups with the same case percentage; train on 4, predict the 5th; rotate. Every woman gets one out-of-fold prediction from a model that never saw her. AUC is computed on those pooled predictions.',
         'Why not one 80/20 split: one split is noisy; CV uses all data for testing.']))
A(('h2', '8.4 Nested cross-validation (the headline number)'))
A(('b', [
    'Problem: if I try 8 models and report the best one\u2019s CV score, I have used the test folds to choose the winner, which is optimistic (like picking the luckiest of 8 coin-flippers).',
    'Solution: **outer loop** of 5 folds. Inside each outer training set, an **inner** 3-fold CV ranks all 8 models; the winner is retrained on the whole outer training set and scored on the untouched outer test fold.',
    'Winners per outer fold (osteopenia+): elastic net, ridge\u2192T, ridge\u2192T, elastic net, LightGBM\u2192T. Osteoporosis: ridge\u2192T in 4 folds, LightGBM\u2192T in 1. Different winners in different folds is normal when models are this close.',
    'Within-fold ranks are pooled (a probability and a negated T-score are on different scales; ranks make them comparable without changing AUC). **This step matters**: an exploratory script that skipped it scored the same predictions 0.712 instead of 0.757 and wrongly showed OST winning.',
    '**Optimism** = leaderboard best \u2212 nested: 0.757 \u2212 0.757 = 0.000 (osteopenia+). For osteoporosis the nested score (0.822) beats the classifier leaderboard (0.809) because the T-score regressors that won the nested folds are not on that leaderboard; it is not evidence that nesting improves a model.',
]))
A(('h2', '8.5 Paired bootstrap confidence interval vs OST'))
A(('b', [
    'Draw 2,820 women **with replacement** (cases and non-cases sampled separately to keep 51.5% prevalence), compute AUC(model) \u2212 AUC(OST) on that same resample. Repeat 1,000 times.',
    'The 2.5th and 97.5th percentiles of those 1,000 differences form the **95% CI**. If it includes 0, the difference is \u201cnot separable\u201d.',
    '**One-sided p** = fraction of the 1,000 differences \u2264 0. Osteopenia+: p = 0.044; osteoporosis: < 0.001.',
    '\u201cPaired\u201d means both scores are judged on the same women each time, which removes the noise from case mix and makes the comparison sharper.',
    'Why the CI not the p-value decides: the CI is the conservative test. A p just under 0.05 can coexist with a CI whose lower end touches 0 (e.g., the osteopenia+ gain over OST itself: p = 0.044, CI [\u22120.001, +0.014] \u2192 not separable).',
]))
A(('h2', '8.6 Calibration and Brier score'))
A(('b', [
    '**Calibration**: if the model says 40% for a group of women, about 40% of them should truly have low BMD. Checked with a reliability curve: sort women into 10 groups by predicted risk and plot mean predicted vs observed fraction. Perfect = the diagonal.',
    '**Brier score** = average of (predicted probability \u2212 actual 0/1)\u00b2. Lower is better. Always predicting the prevalence (0.515) gives 0.515 \u00d7 0.485 \u2248 0.250. The model: **0.205** (sigmoid-calibrated random forest; 0.206 uncalibrated).',
    '**Sigmoid (Platt) calibration** fits a small logistic curve that maps raw forest scores to probabilities, using inner folds.',
    '**Calibration slope** (temporal test): regress outcomes on the model\u2019s log-odds. Slope 1 = spread of risk is right; < 1 = predictions too extreme (overfitting). Got 1.01 (osteopenia+) and 0.90 (osteoporosis).',
    '**Calibration-in-the-large**: mean predicted vs observed risk (50.3% vs 53.1% on the temporal test).',
    '**Calibration vs AUC in one line**: AUC checks whether the women are in the right order; calibration checks whether the numbers themselves are right. A doctor will say the number to a patient, so it has to be right.',
    '**Why a calibrated forest for this analysis**: the main logistic models use balanced class weights, which deliberately push probabilities up for the rare class. Random-forest probabilities tend to bunch toward the middle; sigmoid calibration corrects that.',
]))
A(('h2', '8.7 Sample size: events per predictor'))
A(('b', ['Riley et al. (BMJ 2020) guidance: roughly \u2265 10 events per predictor (EPP) to fit a stable model.',
         'Osteopenia+: the smaller class is the 1,367 non-cases \u2192 1,367 \u00f7 16 = 85 EPP (ample).',
         'Osteoporosis: 156 \u00f7 16 = **9.75 EPP**, just under the guideline (it was 4.75 in the White-only cohort). Doubling the cases is why a small gain over OST is now detectable.']))
A(('h2', '8.8 Understanding which variables matter'))
A(('b', [
    '**Adjusted odds ratios**: from L2 logistic regression with all predictors; CIs from 500 stratified bootstrap refits. \u201cAdjusted\u201d = effect of one variable holding the others constant.',
    '**Permutation importance**: shuffle one column in the test fold and measure how much AUC drops. Fast, but a variable with a near-twin (weight vs BMI) looks unimportant because the twin covers for it.',
    '**Single-variable ablation**: refit the model without the variable; Holm-corrected for 15 tests (Holm adjusts p-values upward so testing many variables doesn\u2019t create false positives).',
    '**Block ablation**: drop correlated variables together (weight + BMI) to see their joint value. This is the honest answer to \u201chow much does body size matter?\u201d',
    '**Tree \u201cGini\u201d importances are deliberately not reported**: they are biased toward continuous variables and had inverted the real ranking.',
]))

# ---------------------------------------------------------------------------------------------
A(('h1', '9. The duplicate-record discovery (know this cold)'))
A(('p', 'This happened in the original White-only cohort, so the numbers in this section are from that cohort. The all-races cohort passes the same check: 3,306 of 3,318 records have a complete fingerprint, and none match.'))
A(('n', [
    'An early version loaded six cycles, including both the separate 2017\u201318 files and the combined 2017\u20132020 P_ files.',
    'Because the CDC re-numbered people in the P_ release, 2017\u201318 IDs (93,703\u2013102,956) and P_ IDs (109,263\u2013124,822) never overlap. A normal duplicate-ID check found nothing.',
    '176 cohort women were therefore present twice. Cross-validation splits rows, not people, so one copy often landed in training and its twin in testing. Flexible models (especially random forest) recognised the twin, inflating AUC.',
    'I detected it because the gain over OST was far bigger than any comparable published study, and the most flexible model was winning by the most.',
    'Fix: drop the separate 2017\u201318 cycle, and add a **fingerprint audit**: if any two records share femoral-neck BMD, total-hip BMD, weight, height and age, the program stops. It checks 1,306 complete records and finds 0 matches.',
    'All earlier AUCs (0.810, 0.806, 0.833) are withdrawn. **Never quote them.**',
]))
A(('table', [
    ['Stage (same 15 variables, same 8 models)', 'n', 'Best AUC', 'OST', 'Gain vs OST [95% CI]'],
    ['A. 6 cycles, all DXA (duplicates present)', '1,484', '0.836', '0.747', '+0.089 [+0.070, +0.107]'],
    ['B. 6 cycles, postmenopausal only', '1,272', '0.831', '0.733', '+0.098 [+0.077, +0.120]'],
    ['C. 5 cycles, duplicates removed, all DXA', '1,308', '0.763', '0.753', '+0.010 [\u22120.005, +0.024]'],
    ['D. 5 cycles, postmenopausal (final)', '1,111', '0.755', '0.739', '+0.016 [\u22120.001, +0.030]'],
], [2.6, 0.6, 0.8, 0.6, 1.9]))
A(('p', '**Interpretation**: removing duplicates alone (A\u2192C) cost 0.073; restricting to postmenopausal alone (A\u2192B) cost only 0.005. The \u201cbeats OST\u201d result disappears at stage C, before the menopause restriction. So the drop is the leak, not the narrower cohort.'))

# ---------------------------------------------------------------------------------------------
A(('h1', '10. Results in full'))
A(('h2', '10.1 Who the women were (Table 1)'))
A(('b', [
    'Mean age 58.3; mean weight 76.1 kg; mean BMI 29.5. NH White 1,111, NH Black 660, Mexican American 441, Other Hispanic 315, Other / multiracial 293.',
    'Women with osteoporosis vs normal: **24 kg lighter** (60.0 vs 83.8), BMI 24.2 vs 32.0, postmenopausal longer (14.8 vs 11.7 y), more ever-smokers (54% vs 40%), more prior fractures (22% vs 9%), more family history (28% vs 16%), lower income ratio (2.3 vs 2.8), less estrogen use (27% vs 33%), less diabetes (10% vs 19%).',
    'Every difference points in the clinically expected direction, which is a good sanity check on the data.',
]))
A(('h2', '10.2 Model comparison (5-fold CV, osteopenia or worse)'))
A(('table', [
    ['Model', 'Osteopenia+ AUC', 'Osteoporosis AUC (classifiers)', 'Train AUC (osteopenia+)'],
    ['Ridge \u2192 T-score', '0.758', '\u2014', '\u2014'],
    ['Logistic regression (L2)', '0.756', '0.809', '0.764'],
    ['Elastic-net logistic', '0.756', '0.809', '0.764'],
    ['LightGBM \u2192 T-score', '0.756', '\u2014', '\u2014'],
    ['LightGBM', '0.754', '0.792', '0.786'],
    ['XGBoost', '0.751', '0.789', '0.809'],
    ['RF \u2192 T-score', '0.748', '\u2014', '\u2014'],
    ['Random forest', '0.742 (OOB 0.741)', '0.794', '1.000 (by design)'],
    ['OST formula (benchmark)', '0.751', '0.800', '\u2014'],
    ['Weight alone (benchmark)', '0.746', '0.791', '\u2014'],
], [2.3, 1.4, 1.6, 1.3]))
A(('p', 'Osteopenia+ column: the variable-ablation baseline, where all eight models use the same folds. The classifier leaderboard file gives logistic regression 0.757. T-score regressor AUCs for osteoporosis are not saved separately; they won 5 of 5 nested folds, which is why the nested estimate (0.822) is above every classifier.'))
A(('h2', '10.3 Nested CV verdict (the bottom line)'))
A(('table', [
    ['Target', 'Cases', 'Nested AUC', 'Comparator', 'Comp. AUC', 'Gain [95% CI]', 'p', 'Verdict'],
    ['T \u2264 \u22121.0', '1,453', '0.757', 'OST', '0.751', '+0.007 [\u22120.001, +0.014]', '0.044', 'Not separable'],
    ['T \u2264 \u22121.0', '1,453', '0.757', 'Weight alone', '0.746', '+0.011 [+0.002, +0.020]', '0.008', 'Beats'],
    ['T \u2264 \u22122.5', '156', '0.822', 'OST', '0.800', '+0.021 [+0.008, +0.035]', '<0.001', 'Beats'],
    ['T \u2264 \u22122.5', '156', '0.822', 'Weight alone', '0.791', '+0.031 [+0.015, +0.049]', '<0.001', 'Beats'],
], [0.75, 0.55, 0.7, 0.9, 0.65, 1.5, 0.5, 0.8]))
A(('img', os.path.join(CH, 'delta_vs_ost.png'), 5.6, 'Gain over each comparator with 95% bootstrap CI. Teal = interval clears zero.'))
A(('callout', ['**How to say it**: \u201cThe model beats OST for osteoporosis: +0.021, with a confidence interval that clears zero. For osteopenia or worse it is comparable to OST: +0.007, with an interval that touches zero.\u201d Always name the target.',
               '**Why osteoporosis changed from the White-only study** (+0.007, not separable): twice as many cases (156 vs 76), so the confidence interval narrowed enough to exclude zero. The White-only interval [\u22120.016, +0.030] already included +0.02.']))
A(('h2', '10.4 Odds ratios'))
A(('img', os.path.join(CH, 'forest.png'), 5.4, 'Adjusted odds ratios for osteopenia or worse. Colored = 95% CI excludes 1.'))
A(('table', [
    ['Predictor', 'Unit', 'OR (95% CI)', 'Reading'],
    ['Weight', 'per 10 kg', '0.47 (0.42\u20130.54)', 'Each 10 kg roughly halves the odds'],
    ['Any prior fracture', 'yes vs no', '2.09 (1.60\u20132.76)', 'About double the odds'],
    ['Family history of osteoporosis', 'yes vs no', '1.37 (1.07\u20131.74)', '37% higher odds'],
    ['Age', 'per 5 years', '1.22 (1.10\u20131.35)', '22% higher odds per 5 years'],
    ['BMI', 'per 5 kg/m\u00b2', '1.22 (1.02\u20131.44)', 'Leftover of weight (r = 0.93) \u2014 no clinical meaning'],
    ['PHQ-9', 'per 5 points', '1.10 (1.00\u20131.20)', 'Small; lower CI at 1.00'],
    ['Years since menopause', 'per 5 years', '1.07 (1.02\u20131.13)', '7% higher odds per 5 years'],
    ['Parental hip fracture', 'yes vs no', '1.21 (0.90\u20131.62)', 'ns'],
    ['Ever smoked', 'yes vs no', '1.15 (0.95\u20131.39)', 'ns'],
    ['Oral steroids', 'yes vs no', '1.14 (0.83\u20131.53)', 'ns'],
    ['Sleep', 'per 1 hour', '1.02 (0.97\u20131.08)', 'ns'],
    ['Alcohol none', 'vs < 3/day', '1.02 (0.85\u20131.25)', 'ns'],
    ['Income-to-poverty ratio', 'per 1 unit', '1.00 (0.95\u20131.06)', 'ns (was 0.90 in White-only)'],
    ['Ever used estrogen', 'yes vs no', '0.88 (0.73\u20131.05)', 'ns (was 0.59 in White-only)'],
    ['Alcohol 3+/day', 'vs < 3/day', '0.84 (0.61\u20131.13)', 'ns'],
    ['Diabetes', 'yes vs no', '0.77 (0.60\u20131.01)', 'ns (paradox direction)'],
], [1.8, 0.9, 1.3, 2.4]))
A(('p', '**Permutation importance**: shuffling weight costs 0.276 AUC (logistic) / 0.173 (forest); the next variable costs about 0.010 (prior fracture). Weight is more than ten times ahead.'))
A(('p', '**Coefficient sign check**: BMI\u2019s standardised coefficient is positive (+0.25), the \u201cwrong\u201d sign, because weight (\u22121.33) absorbs the adiposity effect and BMI becomes a leftover that mostly encodes height. That has no clinical meaning; it\u2019s a known effect of collinear predictors. No coefficient exceeded |2.0|, so there was no sign of a leaked scan variable.'))
A(('h2', '10.5 Ablation'))
A(('table', [
    ['Test', 'Variables', 'AUC', 'Change vs full (0.758) [95% CI]'],
    ['Drop body size (weight + BMI)', '13', '0.590', '\u22120.166 [0.145, 0.188] \u2014 large'],
    ['Drop menopause/hormone vars', '13', '0.758', '0.000 [\u22120.003, 0.002]'],
    ['Drop lifestyle vars', '13', '0.759', '+0.001'],
    ['Drop history/family vars', '11', '0.750', '\u22120.008 [0.002, 0.013] \u2014 small but detectable'],
    ['Keep ONLY age + weight', '2', '0.750', '\u22120.008 [\u22120.000, 0.015] \u2014 not detectable'],
    ['Keep ONLY age + BMI', '2', '0.726', '\u22120.031 [0.020, 0.042]'],
], [2.4, 0.8, 0.6, 2.6]))
A(('p', 'Single-variable ablation (ridge \u2192 T-score): only weight (drop costs 0.024 [0.015, 0.033]) and prior fracture (0.006 [0.002, 0.009]) had intervals clear of zero. Every other single variable cost about 0.002 or less.'))
A(('h2', '10.6 Calibration (slide 17) and DXA referral (slide 18)'))
A(('img', os.path.join(OUT, 'calibration_curve.png'), 4.0, 'Out-of-fold calibration, osteopenia or worse.'))
A(('p', '**How to read the curve**: women are sorted by predicted risk into ten equal groups (about 282 each). Across = the group\u2019s average prediction; up = the fraction whose scan really showed osteopenia or worse. The dashed diagonal is perfect agreement. Teal = sigmoid-calibrated random forest (Brier 0.205, AUC 0.745); orange = uncalibrated (0.206, 0.742).'))
A(('table', [
    ['Decile', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10'],
    ['Predicted', '0.19', '0.28', '0.35', '0.42', '0.49', '0.55', '0.62', '0.69', '0.77', '0.84'],
    ['Observed', '0.17', '0.25', '0.39', '0.39', '0.50', '0.54', '0.56', '0.69', '0.82', '0.84'],
], [0.9] + [0.55] * 10))
A(('table', [
    ['Model said', 'Women', 'Average predicted', 'Really had it'],
    ['Under 30%', '489', '23%', '21%'],
    ['30\u201350%', '835', '40%', '40%'],
    ['50\u201370%', '829', '60%', '58%'],
    ['70% or more', '667', '79%', '81%'],
    ['All women', '2,820', '51.9%', '51.5%'],
], [1.6, 1.0, 1.6, 1.4]))
A(('b', [
    'Largest gap in any decile is about 6 points, with dots on both sides of the line: no systematic over- or under-prediction.',
    'Predictions range from 13% to 89%. The model never claims certainty, which is honest for an AUC of about 0.75.',
    'On the newer survey years (trained 2005\u20132014, tested 2017\u20132020, unweighted logistic regression) the calibration slope was 1.01, so the probabilities held up over time even though the ranking edge over OST did not.',
]))
A(('p', '**Referral rule**: scan every woman whose predicted risk is at or above a threshold. Same calibrated forest, out-of-fold, 2,820 women (1,453 osteopenia+, 156 osteoporosis):'))
A(('table', [
    ['Refer if risk \u2265', 'DXAs ordered', 'Osteopenia+ found (sens.)', 'Missed', 'Osteoporosis found', 'PPV', 'NPV', 'Scans avoided'],
    ['50%', '1,496', '1,019 (70.1%)', '434', '136 / 156', '68.1%', '67.2%', '1,324 (47%)'],
    ['40%', '1,906', '1,196 (82.3%)', '257', '146 / 156', '62.7%', '71.9%', '914 (32%)'],
    ['35%', '2,137', '1,294 (89.1%)', '159', '151 / 156', '60.6%', '76.7%', '683 (24%)'],
    ['30%', '2,331', '1,350 (92.9%)', '103', '154 / 156', '57.9%', '78.9%', '489 (17%)'],
    ['25%', '2,493', '1,393 (95.9%)', '60', '\u2014', '55.9%', '\u2014', '327 (12%)'],
    ['Scan all', '2,820', '1,453 (100%)', '0', '156 / 156', '51.5%', '\u2014', '0'],
], [0.9, 0.8, 1.2, 0.6, 0.9, 0.6, 0.6, 0.9]))
A(('b', [
    '**PPV** (\u201cscans that find a case\u201d) = cases found \u00f7 scans ordered. **NPV** = women not referred who really are fine \u00f7 all not referred. **Scans per case** = 1/PPV: 1.65 at 35% vs 1.94 if everyone is scanned.',
    '**Why osteoporosis is caught so well by a rule built for osteopenia+**: women with osteoporosis are at the extreme (lightest, oldest), so nearly all get high predicted risk. At 35% only 5 of 156 fall below the line.',
    'The thresholds are round numbers shown side by side, not tuned to look good. A clinic picks one based on scanner capacity and how costly a missed case is.',
    'Fixed probability thresholds depend on local prevalence (which rose over time in NHANES), so a clinic should re-check them on its own patients.',
]))
A(('p', '**Rank-based rule** (\u201cscan the top X%\u201d, from nested-CV ranks): top 50% \u2192 1,410 scans, 991 cases (68.2% sensitivity, PPV 70.3%); a random half would find about 0.5 \u00d7 1,453 \u2248 727. Top 25% \u2192 705 scans, 564 cases, PPV 80.0%. These rank rules don\u2019t depend on calibration.'))
A(('h2', '10.7 Temporal validation'))
A(('table', [
    ['', 'Osteopenia+', 'Osteoporosis'],
    ['Train (2005\u20132014)', '1,948 women, 990 cases', '1,948 women, 103 cases'],
    ['Test (2017\u20132020)', '872 women, 463 cases (53.1%)', '872 women, 53 cases (6.1%)'],
    ['Model chosen on training only', 'RF \u2192 T-score', 'Ridge \u2192 T-score'],
    ['Test AUC (chosen model)', '0.733', '0.805'],
    ['Test AUC, all 8 models', '0.733\u20130.762', '0.779\u20130.806'],
    ['OST on test', '0.753 (\u0394 \u22120.020 [\u22120.035, \u22120.004], **OST better**)', '0.782 (\u0394 +0.024 [\u22120.006, +0.051], not separable)'],
    ['Logistic regression vs OST', '0.762 (\u0394 +0.010 [\u22120.003, +0.023])', '0.802 (\u0394 +0.020 [\u22120.012, +0.051])'],
    ['Mean predicted vs observed', '50.3% vs 53.1%', '5.1% vs 6.1%'],
    ['Calibration slope', '1.01', '0.90'],
    ['Brier (constant)', '0.198 (0.250)', '0.050 (0.057)'],
], [2.0, 2.3, 2.3]))
A(('p', '**Why the selected model lost to OST**: in training-years CV all eight algorithms were within 0.011 of each other, so the \u201cwinner\u201d (RF \u2192 T-score) was nearly a coin toss, and it happened to transfer worst. Plain logistic regression tied OST. Lesson: when models tie, prefer the simplest. Prevalence by cycle: 48.1%, 49.0%, 50.7%, 54.5%, 53.1% \u2014 a smaller drift than in the White-only cohort (53 \u2192 64%), and the probabilities stayed well calibrated.'))
A(('h2', '10.8 Pre-specified add-ons and sensitivity analyses'))
A(('img', os.path.join(CH, 'arms.png'), 5.4, 'Change in AUC when each variable set is added, compared with a base model on the same women.'))
A(('table', [
    ['Arm', 'Women', 'Base AUC', 'Arm AUC', 'Change [95% CI]'],
    ['C: vitamin D + calcium intake', '2,412', '0.759', '0.758', '\u22120.001 [\u22120.003, +0.002]'],
    ['D: serum 25(OH)D', '2,387', '0.748', '0.748', '\u22120.000 [\u22120.003, +0.001]'],
    ['E: rheumatoid arthritis', '2,446', '0.752', '0.752', '\u22120.001 [\u22120.001, +0.000]'],
    ['F: PHQ-9 \u2265 10 (replaces score)', '2,815', '0.760', '0.759', '\u22120.001 [\u22120.002, +0.001]'],
    ['I: MET-min/week + sitting', '2,459', '0.761', '0.765', '**+0.004 [+0.000, +0.008]**'],
    ['I2: moderate + vigorous min + sitting', '2,459', '0.761', '0.766', '**+0.004 [+0.001, +0.009]**'],
    ['J: sleep in 5 bands (replaces hours)', '2,807', '0.757', '0.758', '+0.001 [\u22120.002, +0.003]'],
], [2.4, 0.7, 0.8, 0.8, 1.8]))
A(('b', ['Physical activity is the only add-on with a detectable gain, and it is tiny (+0.004). It was not detectable in the smaller White-only cohort.',
         'Diabetes: borderline as diabetic, or diabetes removed \u2192 AUC 0.758 / 0.757.',
         'Outcome at one site only: femoral neck 0.753 (1,401 cases), total hip 0.769 (952 cases). Not compared directly with the headline because it\u2019s a different outcome.',
         '**MET-minutes** (WHO GPAQ approach): vigorous work/recreation 8 METs, moderate work/recreation and walking/cycling 4 METs, \u00d7 days \u00d7 minutes per day, summed. Heavily skewed, so log-transformed.']))

# ---------------------------------------------------------------------------------------------
A(('h1', '11. What the results mean, through a clinician\u2019s eyes'))
A(('h2', '11.1 The physiology behind each significant predictor'))
A(('b', [
    '**Low body weight (OR 0.47 per 10 kg)**: Bone responds to the load it carries (Wolff\u2019s law), so heavier women have more mechanical stimulus. After menopause, fat tissue becomes the main source of estrogen (the enzyme aromatase converts adrenal androgens to estrone), and estrogen protects bone. Heavier women also tend to have more muscle, and muscle pull strengthens bone. Clinically, low body weight / low BMI is one of the best-established risk factors, which is why OST, ORAI and FRAX all use it.',
    '**Prior fracture (OR 2.09)**: a fracture from minor trauma is itself evidence of fragile bone. In clinical practice, a fragility fracture often prompts evaluation regardless of age.',
    '**Family history (OR 1.37)**: peak bone mass is largely inherited; a parent with osteoporosis signals lower peak bone mass.',
    '**Age (OR 1.22 per 5 years) and years since menopause (OR 1.07 per 5 years)**: bone loss continues every year after menopause, fastest in the first 5\u201310 years.',
    '**Depression score (OR 1.10 per 5 points)**: depression (and some antidepressants, e.g. SSRIs) are linked to lower BMD in other studies; the effect here is small and borderline.',
    '**What changed from the White-only cohort**: estrogen use (0.59 \u2192 0.88) and income (0.90 \u2192 1.00) lost significance. Hormone-therapy use and income differ between groups (estrogen use 44% in White women vs 21\u201329% in others), which can shift adjusted estimates in a pooled model.',
]))
A(('h2', '11.2 Why the \u201cknown\u201d risk factors weren\u2019t significant'))
A(('b', [
    '**Smoking**: more common in the osteoporosis group (54% vs 40%), but part of its effect works through lower body weight; once weight is in the model, the remaining effect is not detectable (OR 1.15, 0.95\u20131.39).',
    '**Steroids**: OR 1.14 in the expected direction, but only 7.6% of women reported it, so the CI is wide.',
    '**Diabetes**: OR 0.77. Type 2 diabetes is linked to higher BMD (often heavier, higher insulin) yet more fractures (poorer bone quality, falls). This \u201cdiabetic bone paradox\u201d means BMD-based outcomes understate diabetic risk.',
    '**Vitamin D, sleep, rheumatoid arthritis**: real biological links exist, but single self-reports and one-day diet recalls are noisy, and reverse causation is possible (women told they have low bone density start supplements). They don\u2019t sharpen the referral decision.',
]))
A(('h2', '11.3 How a clinic could use this'))
A(('b', [
    '**Bottom line for a doctor**: every postmenopausal woman under 65 should have her weight and age turned into a risk estimate (OST or this model). A prior fragility fracture or a family history of osteoporosis is a strong reason to scan. Extra lifestyle questions won\u2019t improve the referral decision much.',
    '**Choosing a threshold** depends on goals. To miss very few, use 25\u201330% risk (finds 93\u201396%). For a balance, 35% finds 89% and avoids 24% of scans. With limited DXA access, 50% finds 70% and avoids 47% of scans.',
    '**Osteopenia vs osteoporosis**: missing osteopenia is less urgent than missing osteoporosis, because osteopenia alone often doesn\u2019t warrant medication (FRAX helps decide). The osteoporosis model is the one with a small real edge over OST (+0.021).',
    '**Before deployment**: recalibrate the baseline risk to the local population, check calibration in each patient group, and validate externally. The temporal test showed the edge over OST is fragile.',
    '**What the model adds over OST**: a calibrated probability you can explain to a patient (\u201cabout a 6-in-10 chance your bone density is low\u201d), explicit referral thresholds with known trade-offs, and a small gain for osteoporosis.',
]))
A(('h2', '11.4 Talking to a patient (example)'))
A(('callout', '\u201cBased on your weight, age and history, women like you have roughly a 65% chance of having lower-than-normal bone density. '
                'That\u2019s above our threshold, so I recommend a bone-density scan. If it shows osteoporosis, there are effective treatments that lower fracture risk.\u201d', 'EEF3F6'))

# ---------------------------------------------------------------------------------------------
A(('h1', '12. How this compares with published studies'))
A(('table', [
    ['Study', 'Population / design', 'AUC', 'Takeaway'],
    ['Zheng 2025 (JAMA Netw Open)', 'WHI, women 50\u201364, USPSTF tools', '0.63\u20130.66', 'Current tools are weak in this age group'],
    ['Wu 2023 (Prev Med Rep)', 'NHANES postmenopausal women', '0.752 (LR), 0.764 (Bayesian net)', 'Very close to mine'],
    ['Shim 2020 (Arch Osteoporos)', 'Korean postmenopausal women, survey data', '0.65\u20130.74', 'Similar range'],
    ['Huang 2026 (meta-analysis)', '21 studies, postmenopausal women', 'Pooled \u2248 0.77; ML 0.74 vs regression 0.75', 'ML \u2248 regression'],
    ['Christodoulou 2019', '71 clinical-prediction studies', '\u2014', 'No average benefit of ML over logistic regression'],
    ['Xu 2024 (Front Public Health)', 'NHANES, ML for low bone density; temporal split', '\u2014', 'Regression matched ML; I followed its temporal design'],
    ['Tang 2026; Sun 2026', 'NHANES/Chinese models with external validation', '0.80 \u2192 0.74; 0.75', 'External validation lowers AUC by ~0.03\u20130.06'],
], [1.6, 2.0, 1.4, 1.6]))
A(('p', '**Where my gain sits**: published studies with plausible OST performance report ML gains of about +0.02 to +0.05, mostly without a formal test. My osteoporosis gain (+0.021, formally tested) is at the bottom of that range; my osteopenia+ gain (+0.007) is below it. See the separate specialist briefing for the full literature comparison.'))
A(('p', '**Why some papers report AUC > 0.85**: they include men (easier separation), older adults, lab or imaging inputs, self-reported diagnosis as the outcome, or a single random split. Some NHANES studies may also pool the overlapping 2017\u201318 and 2017\u20132020 releases. My study uses none of those and audits for duplicates.'))

# ---------------------------------------------------------------------------------------------
A(('h1', '13. Limitations, and how I would address each'))
A(('table', [
    ['Limitation', 'Why it matters', 'How to address'],
    ['No external validation', 'Real clinics differ from NHANES; temporal test already showed the edge is fragile', 'Test on a health-system or WHI/KNHANES cohort'],
    ['Few osteoporosis cases (156; 9.75 EPP; 16\u201376 per race group)', 'Group-level osteoporosis results unreliable', 'Pool more cycles; external data'],
    ['Broad race categories; ages 50\u201365 only', '\u201cOther / multiracial\u201d mixes Asian and multiracial women', 'Use newer NHANES categories that separate Asian women; ages 50\u201379'],
    ['No survey weights', 'Not a U.S.-population estimate', 'Weighted analysis on a contiguous cycle set'],
    ['Cross-sectional', 'Predicts current BMD, not future fracture', 'Cohort with fracture follow-up'],
    ['Hip only', 'Spine osteoporosis can be missed', 'Add spine DXA where available'],
    ['Self-reported inputs', 'Recall errors', 'Use medical records in validation'],
    ['Survey answers \u2260 clinic answers; no falls data', 'Inputs may behave differently in practice', 'Clinic pilot; add falls history'],
], [2.0, 2.2, 2.3]))

# ---------------------------------------------------------------------------------------------
A(('h1', '14. Race: per-group results and race as an input'))
A(('p', 'The headline model does not use race. Two extra analyses (outputs/all_races, run 21 December 2026) check how it performs in each group and what happens if race is added as an input.'))
A(('h2', '14.1 Performance within each group (headline model, no race)'))
A(('table', [
    ['Group', 'n', 'Osteopenia+: model / OST', 'Osteoporosis cases', 'Osteoporosis: model / OST'],
    ['NH White', '1,111', '0.750 / 0.739', '76', '0.797 / 0.780'],
    ['NH Black', '660', '0.764 / 0.768', '18', '0.936 / 0.924'],
    ['Mexican American', '441', '0.702 / 0.692', '16', '0.825 / 0.797'],
    ['Other Hispanic', '315', '0.754 / 0.744', '17', '0.785 / 0.746'],
    ['Other / multiracial', '293', '0.715 / 0.738', '29', '0.729 / 0.705'],
], [1.6, 0.6, 1.6, 1.1, 1.6]))
A(('b', ['For osteopenia or worse, the model is within about 0.03 of OST in every group: slightly ahead in White and Hispanic women, slightly behind in Black and Other / multiracial women.',
         'Osteoporosis group results rest on 16\u201376 cases and are unreliable (the Black-women AUC of 0.94 comes from 18 cases). No group-level CIs were computed; treat this as a check, not a finding.',
         'Group AUCs come from the pooled model\u2019s out-of-fold scores, ranked within fold.']))
A(('h2', '14.2 Adding race as an input (sensitivity analysis)'))
A(('table', [
    ['Model', 'Target', 'Nested AUC', 'OST', 'Gain [95% CI]', 'Verdict'],
    ['15 predictors (headline)', 'Osteopenia+', '0.757', '0.751', '+0.007 [\u22120.001, +0.014]', 'Not separable'],
    ['+ race indicators', 'Osteopenia+', '0.768', '0.751', '+0.017 [+0.007, +0.026]', 'Beats'],
    ['15 predictors (headline)', 'Osteoporosis', '0.822', '0.800', '+0.021 [+0.008, +0.035]', 'Beats'],
    ['+ race indicators', 'Osteoporosis', '0.820', '0.800', '+0.020 [+0.001, +0.038]', 'Beats (borderline)'],
], [1.6, 1.0, 0.8, 0.6, 1.7, 1.0]))
A(('b', ['Race helps osteopenia+ but not osteoporosis. At the same weight and age, average bone density differs by group (Black women are heavier AND have much higher BMD, mean T \u22120.44; Other / multiracial women, including Asian women, are lighter with lower BMD, mean T \u22121.42). OST ignores this; race lets the model adjust the baseline.',
         '**Why the headline leaves race out**: race is a social category, not biology; race-based adjustments in kidney-function (eGFR) and lung-function equations have recently been withdrawn; and the race-free model is already close to OST in every group.',
         'All groups were scored against the White-female T-score reference, as ISCD recommends for U.S. practice.',
         '**Correction to earlier notes**: an earlier version of the exploratory script reported the no-race model at 0.712 (worse than OST). That was a scoring bug (scores from different model types pooled without ranking within folds). The corrected value is 0.757. The manuscript draft\u2019s 0.757 / 0.822 matches the corrected run.']))
A(('h2', '14.3 Other future work'))
A(('b', ['External validation; explain the prevalence drift (check NHANES DXA scanner/software documentation; test intercept recalibration).',
         'Decision-curve analysis (net benefit across thresholds); formal equivalence testing vs OST/ORAI/OSIRIS/FRAX with a pre-agreed margin; SHAP explanations; rule-out analysis (NPV at a high-sensitivity threshold).',
         'Alternatives to race: body composition (waist, arm circumference), measured height loss, group-specific recalibration of one race-free model.',
         'New predictors: falls, kyphosis, early/surgical menopause, bone-affecting medicines (PPIs, aromatase inhibitors, thyroid hormone, anticonvulsants), optional routine labs.',
         'A nomogram/point score and an open-source web calculator; a primary-care pilot.']))

# ---------------------------------------------------------------------------------------------
A(('h1', '15. Glossary'))
A(('table', [
    ['Term', 'Plain-English meaning'],
    ['AUC (ROC)', 'Chance the model ranks a random case above a random non-case. 0.5 = coin flip, 1 = perfect'],
    ['Ablation', 'Retrain without a variable to see how much it was contributing'],
    ['Bootstrap', 'Resample the data with replacement many times to measure uncertainty'],
    ['Brier score', 'Average squared error of predicted probabilities; lower is better'],
    ['Calibration', 'Whether predicted probabilities match observed rates'],
    ['Class weights', 'Making rare cases count more during training'],
    ['Confidence interval (95%)', 'Range of values compatible with the data; if it includes 0 for a difference, no detectable difference'],
    ['Cross-validation', 'Rotate which part of the data is used for testing so every record is tested once'],
    ['Data leakage', 'Test information sneaking into training (e.g., duplicate records), inflating accuracy'],
    ['DXA', 'Dual-energy X-ray absorptiometry, the bone-density scan'],
    ['EPP', 'Events per predictor; sample-size rule of thumb (\u2265 10)'],
    ['Imputation', 'Filling in missing values (here, with the training-fold median)'],
    ['Nested CV', 'Model selection done inside the training data, so the final score is unbiased'],
    ['Odds ratio', 'How the odds of the outcome multiply per unit change in a predictor'],
    ['OOB (out-of-bag)', 'Random-forest self-test using trees that didn\u2019t see a given record'],
    ['OST', 'Osteoporosis Self-assessment Tool: 0.2 \u00d7 (weight kg \u2212 age)'],
    ['Overfitting', 'Memorising training data instead of learning patterns that generalise'],
    ['PPV / NPV', 'Of those flagged / not flagged, the share correctly classified'],
    ['Regularisation', 'A penalty that keeps a model simple to prevent overfitting'],
    ['Sensitivity / specificity', 'Share of cases caught / share of non-cases correctly cleared'],
    ['T-score', 'SDs of bone density below a healthy young adult'],
    ['Temporal validation', 'Train on earlier years, test on later years'],
], [1.8, 4.7]))

# ---------------------------------------------------------------------------------------------
A(('h1', '16. Anticipated questions: full bank'))
A(('h2', 'About the question and design'))
A(('qa', [
    ('Why women 50\u201365 and not everyone?', 'That is the screening gap: over 65 everyone should be scanned, and under 50 postmenopausal osteoporosis is uncommon. Doctors need a pre-screen most in 50\u201364.'),
    ('Why not include men?', 'Screening guidelines for men differ and the evidence is weaker; mixing sexes also inflates AUC because sex alone separates bone density.'),
    ('Is NHANES DXA representative of clinical DXA?', 'It uses standard Hologic scanners and trained technicians with a strict protocol, so measurement quality is high. But participants are volunteers in a survey, not patients.'),
    ('Why didn\u2019t you use survey weights?', 'My goal was prediction accuracy within the sample, not a national prevalence estimate. Weights also complicate cross-validation. It\u2019s listed as a limitation and future work.'),
    ('Did you need IRB approval?', 'NHANES is public, de-identified data, so it is generally exempt. [State what your fair\u2019s SRC required and what you filed.]'),
]))
A(('h2', 'About methods'))
A(('qa', [
    ('What is overfitting and how did you prevent it?', 'Memorising noise in the training data. I used regularisation, shallow boosted trees, cross-validation, nested CV, and a temporal test. Zero optimism (0.000) and a calibration slope of 1.01 on newer data show overfitting was small.'),
    ('Why median imputation rather than something fancier?', 'Missingness was low (3.4% of values; max 14.6%, most < 6%), median imputation is simple and done inside each fold so it can\u2019t leak, and a complete-case check gave nearly the same AUC (0.750 vs 0.756). Multiple imputation is on my future-work list.'),
    ('Why not just drop women with missing answers?', 'Women with a gap had more osteoporosis (8.0% vs 4.4%). Dropping them would lose 45% of osteoporosis cases and bias the sample, and income gaps were more common in Hispanic and Black women, so it would also skew the race mix.'),
    ('How did you turn the raw NHANES files into a dataset?', 'Downloaded 14 modules for each of 5 cycles, kept 77 named columns, decoded each variable with its own missing codes and plausibility range, joined the files on the respondent ID (SEQN), stacked the cycles into 56,769 rows, then derived the 15 predictors and the T-score behind an allow-list.'),
    ('Why AUC and not accuracy?', 'Accuracy depends on one threshold and on prevalence: with 5.5% osteoporosis, predicting \u201cno\u201d for everyone is 94.5% accurate but useless. AUC covers all thresholds.'),
    ('What if two models disagree on which variables matter?', 'Permutation importance and ablation answer different questions; when they disagree, collinearity is usually why. Block ablation settles it: weight + BMI together are worth 0.166 AUC.'),
    ('How do you know there was no leakage of the scan into the inputs?', 'An allow-list of 15 named variables, a deny-list assertion for every DXA column, and a coefficient check (no standardised coefficient > 2.0). Plus the AUC is modest; leaks usually produce suspiciously high AUCs.'),
    ('Why seed 42?', 'Any fixed seed works; it makes the run reproducible. I also checked robustness with 3-fold nested CV and different random-forest leaf sizes.'),
    ('Why compare to weight alone?', 'To see if the model adds anything beyond the single strongest variable. It does, slightly: +0.011 for osteopenia+ and +0.031 for osteoporosis.'),
    ('Why include all races instead of one group?', 'A screening tool has to work for every patient. The T-score reference is the same for everyone in U.S. guidance, so the outcome means the same thing in every group. I report results per group so judges can see it works across them.'),
]))
A(('h2', 'About results'))
A(('qa', [
    ('So did machine learning beat the simple formula?', 'For osteoporosis, yes: +0.021 AUC with a 95% interval clear of zero. For osteopenia or worse it was comparable (+0.007, not separable), and on the newest survey years the osteopenia edge did not hold. The information is mostly in weight and age, and simple logistic regression did as well as complex models \u2014 which agrees with the medical literature.'),
    ('How do you know the predicted probabilities are right?', 'Calibration: I grouped women by predicted risk and compared with what their scans showed. Women told about 40% really had it 40% of the time; women told 79% had it 81% of the time. Brier score 0.205 vs 0.250 for guessing, and a calibration slope of 1.01 on the newer years.'),
    ('Could a deep neural network do better?', 'Unlikely with a few thousand women and 16 mostly linear inputs. Boosted trees, which capture interactions, didn\u2019t beat logistic regression. Neural networks need much more data.'),
    ('Why is the osteoporosis AUC higher than osteopenia?', 'Osteoporotic women are more extreme (24 kg lighter on average), so they are easier to separate from normal. But with 156 cases it is less certain.'),
    ('What does an OR of 0.47 mean in plain words?', 'For two otherwise similar women, the one 10 kg heavier has about half the odds of low bone density.'),
    ('Why did prevalence increase over time?', 'It rose from about 48% to 54% across cycles. Not established why. Possibilities: real changes (less hormone therapy after 2002, activity, diet), changes in who was sampled, or DXA hardware/software changes. I\u2019d check NHANES technical documentation.'),
    ('Why did the model lose to OST on the newest years?', 'For osteopenia+, the model picked on old data (a random-forest regressor) won by a hair among eight near-identical models, then transferred worst. Logistic regression tied OST. It shows the edge over OST is fragile, which is why I describe the gain as small.'),
    ('What threshold would you recommend?', 'It\u2019s a clinic choice. 35% is a balanced default (finds ~89%, saves ~24% of scans). For an osteoporosis-focused program I\u2019d use the osteoporosis model, which is where the model has a real edge over OST.'),
    ('What surprised you most?', 'How completely weight dominated \u2014 and that my first, exciting result was an artifact of duplicated records. Also that a scoring bug once made the model look worse than OST; checking my own code changed the answer in both directions.'),
]))
A(('h2', 'About your role and process'))
A(('qa', [
    ('What did you do vs your mentors?', '[Be specific and honest.] Example: I wrote and ran the Python pipeline, made the design and validation choices with guidance, found the duplicate problem, and interpreted results; the specialist set the variable list and menopause definition.'),
    ('What would you do differently?', 'Audit the data structure before modelling, pre-register the analysis plan from day one, and plan for external validation data early.'),
    ('How long does the analysis take to run?', 'About 25\u201340 minutes end to end on a laptop; bootstraps, permutation importance, ablations and nested CV dominate.'),
    ('What software did you use?', 'Python 3.12 with pandas, NumPy, scikit-learn, LightGBM, XGBoost and matplotlib.'),
]))

# ---------------------------------------------------------------------------------------------
A(('h1', '17. Numbers cheat sheet'))
A(('table', [
    ['What', 'Number'],
    ['NHANES respondents (5 cycles)', '56,769'],
    ['Cohort: female \u2192 aged 50\u201365 \u2192 DXA \u2192 postmenopausal', '28,644 \u2192 4,317 \u2192 3,318 \u2192 2,820'],
    ['Excluded: still cycling / unknown', '357 / 141'],
    ['By group', 'White 1,111 \u00b7 Black 660 \u00b7 Mexican Am. 441 \u00b7 Other Hisp. 315 \u00b7 Other/multi 293'],
    ['Osteopenia or worse (T \u2264 \u22121.0)', '1,453 (51.5%)'],
    ['Osteoporosis (T \u2264 \u22122.5)', '156 (5.5%)'],
    ['Normal / low bone mass', '1,367 / 1,297'],
    ['Predictors / model columns', '15 / 16 (no race in headline)'],
    ['Raw data', '14 modules \u00d7 5 cycles, 77 columns, joined on SEQN'],
    ['Missing values', '3.4% of values; 69% of women complete; alcohol 14.6%, income 10.0%'],
    ['Complete-case check (osteopenia+)', '0.750 (1,937 women) vs 0.756 imputed'],
    ['Nested-CV AUC osteopenia+ / osteoporosis', '0.757 / 0.822'],
    ['OST AUC (same women)', '0.751 / 0.800'],
    ['Weight-alone AUC', '0.746 / 0.791'],
    ['Gain vs OST [95% CI]', '+0.007 [\u22120.001, +0.014] not separable / +0.021 [+0.008, +0.035] beats'],
    ['With race added', '0.768 (+0.017 vs OST) / 0.820 (+0.020)'],
    ['White-only original cohort (1,111)', '0.747 / 0.786 vs OST 0.739 / 0.780'],
    ['Weight OR per 10 kg', '0.47 (0.42\u20130.54)'],
    ['Prior fracture OR', '2.09 (1.60\u20132.76)'],
    ['Family history OR', '1.37 (1.07\u20131.74)'],
    ['Age OR per 5 y', '1.22 (1.10\u20131.35)'],
    ['Drop weight + BMI', '0.758 \u2192 0.590'],
    ['Age + weight only', '0.750'],
    ['Brier (calibrated) vs constant', '0.205 vs 0.250'],
    ['Calibration by band (predicted \u2192 observed)', '23\u219221, 40\u219240, 60\u219258, 79\u219281%; overall 51.9 vs 51.5%'],
    ['Refer at \u2265 35%', '2,137 DXAs, 1,294 found (89%), 151 / 156 osteoporosis, 683 avoided (24%)'],
    ['Top half by rank', '991 cases vs \u2248 727 random'],
    ['Temporal: train / test', '1,948 / 872 women'],
    ['Temporal test AUC (selected model)', '0.733 (OST 0.753, OST better) / 0.805 (OST 0.782)'],
    ['Temporal calibration', 'slope 1.01; predicted 50.3% vs observed 53.1%'],
    ['Prevalence by cycle', '48, 49, 51, 55, 53%'],
    ['Duplicates found (White-only cohort)', '176 women; AUC inflated by 0.073'],
    ['EPP osteopenia+ / osteoporosis', '85 / 9.75'],
    ['Largest add-on change', '+0.004 (physical activity), just detectable'],
], [3.2, 3.3]))
A(('callout', ['**Never quote** 0.810, 0.806 or 0.833 (duplicated cohort, withdrawn), or 0.712 for all races (scoring bug, corrected to 0.757).',
               '**Always say** \u201cnot separable\u201d for osteopenia+ (never \u201cequivalent\u201d), and \u201cbeats OST for osteoporosis\u201d \u2014 always name the target, and never claim it beats OST for osteopenia or worse.'],
   'FBE3E6'))

render(d, B)
out = os.path.join(HERE, 'Project_Deep_Dive_Study_Guide.docx')
import sys
if len(sys.argv) > 1:
    out = sys.argv[1]   # optional output path (e.g. when the default file is open in Office)
d.save(out)
print('saved', out)
