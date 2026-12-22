"""Narration, explanation and likely questions for every slide.

Shared by build_deck.py (speaker notes) and build_narration_guide.py (narration guide), so the
two can never drift apart. Every number here comes from outputs/*.csv of the current run
(all-races cohort, run 21 Dec 2026) and outputs/all_races/ (per-group and with-race results).
The original White-only results are kept in outputs/white_only/ for comparison.
"""

SLIDES = [
    dict(
        title="Title",
        time="0:30",
        purpose="Introduce yourself and the question in one breath. Judges decide in the first 30 seconds whether they are curious.",
        on_slide="Project title, your name, school, category, and the one-line question: can information from an ordinary doctor's visit flag low bone density without a DXA scan? Subtitle: 2,820 postmenopausal women of all races aged 50–65, benchmarked against the OST formula.",
        script=(
            "Hi, I'm [name] from [school]. My project asks a simple question: can the information a "
            "doctor already collects at an ordinary visit — your age, your weight, a few questions about "
            "your health — tell us which women in their fifties and early sixties probably have low bone "
            "density, without needing a bone scan? I built and tested machine-learning models on national "
            "health survey data from nearly three thousand women of all races to find out."
        ),
        explain=[
            "DXA = dual-energy X-ray absorptiometry, the standard bone-density scan.",
            "Keep the hook short; the details come in the next slides.",
        ],
        questions=[
            ("Why did you pick this topic?",
             "Fill in your personal reason. A good structure: osteoporosis is silent until a bone breaks, "
             "and women under 65 fall into a screening gap, so a simple pre-screen could matter."),
        ],
    ),
    dict(
        title="A silent disease and a screening gap",
        time="1:00",
        purpose="Make the judge care. Establish why women 50–64 specifically are the hard case.",
        on_slide="Three facts: osteoporosis is silent until a fracture; routine DXA starts at 65; younger postmenopausal women are scanned only if judged at risk, and the existing risk tools are only moderately accurate for them (AUC 0.63–0.66).",
        script=(
            "Osteoporosis means bones have lost so much density and strength that they can break from a "
            "minor fall. It has no symptoms — the first sign is often a broken hip, wrist or spine. In the "
            "U.S., routine bone-density scans start at age 65. Women between 50 and 64 are only supposed to "
            "be scanned if their doctor first judges them to be at higher risk. That's what the U.S. "
            "Preventive Services Task Force recommended again in 2025. The problem is that the tools doctors "
            "use for that judgement aren't very accurate in this age group — in a large study of women 50 "
            "to 64, they scored only 0.63 to 0.66 on a scale where 0.5 is a coin flip and 1.0 is perfect. "
            "So many women with low bone density in their fifties are never found."
        ),
        explain=[
            "USPSTF 2025 (JAMA 2025;333:498–508): screen all women ≥ 65; screen postmenopausal women < 65 who are at increased risk, using a clinical risk tool first.",
            "Zheng et al., JAMA Netw Open 2025: in the Women's Health Initiative, women 50–64, USPSTF-cited tools (OST, ORAI, OSIRIS, FRAX) had AUCs about 0.63–0.66 for osteoporosis at any site.",
            "Why women: estrogen protects bone; after menopause estrogen drops and bone loss accelerates for 5–10 years.",
            "Why it matters: low bone density can be treated (calcium/vitamin D, exercise, medicines such as bisphosphonates) before a fracture happens.",
        ],
        questions=[
            ("Why not just scan everyone at 50?",
             "Cost, access and radiation (small) — and most guidelines say the benefit is not proven for everyone that young. A pre-screen lets scans go to the women most likely to benefit."),
            ("What's the difference between osteopenia and osteoporosis?",
             "Both are defined by the T-score. Osteopenia (low bone mass) is between −1.0 and −2.5; osteoporosis is −2.5 or lower. Osteopenia is the early stage."),
        ],
    ),
    dict(
        title="Research question and hypothesis",
        time="0:45",
        purpose="State the testable question and the bar the model has to clear.",
        on_slide="Research question; hypothesis that ML on primary-care information beats OST; the engineering goal; and OST = 0.2 × (weight − age) as the benchmark.",
        script=(
            "My research question was: can machine-learning models, using only information available at a "
            "primary-care visit, identify postmenopausal women aged 50 to 65 with low bone density? I "
            "hypothesised that a model using fifteen risk factors would do better than the simplest existing "
            "tool, called OST — the Osteoporosis Self-Assessment Tool. OST is just 0.2 times weight in "
            "kilograms minus age. Any new model has to beat that, or it isn't adding anything a doctor can't "
            "already do with a scale and a birthday."
        ),
        explain=[
            "OST worked example: a 55-year-old woman weighing 60 kg → 0.2 × (60 − 55) = 1.0. Lower OST = higher risk. A commonly used cutoff in U.S. women is OST < 2.",
            "Why OST is the right benchmark: it is cited by the USPSTF, needs only two inputs, and it was computed on the exact same women — so the comparison is fair.",
            "Hypothesis outcome: supported for osteoporosis, where the model beat OST (+0.021, statistically detectable). For osteopenia or worse it was comparable to OST (+0.007, not separable), and on the newest survey years the selected model did not beat OST for that target.",
        ],
        questions=[
            ("So was your hypothesis right?",
             "For osteoporosis, yes: the model beat OST, by 0.021 AUC with a confidence interval that clears zero. For the broader osteopenia-or-worse target it was comparable to OST; I couldn't separate the two. I report both."),
        ],
    ),
    dict(
        title="Data: a national survey with real bone scans",
        time="0:45",
        purpose="Show the data are real, national, and include an actual bone scan to check predictions against.",
        on_slide="NHANES: national CDC survey combining interview, physical exam and lab; five cycles with hip DXA (2005–06, 2007–08, 2009–10, 2013–14, 2017–Mar 2020); 56,769 respondents. Final cohort per cycle: 337, 539, 525, 547, 872 women.",
        script=(
            "I used NHANES, the National Health and Nutrition Examination Survey run by the CDC. Every two "
            "years it interviews thousands of Americans, gives them a physical exam in a mobile clinic, and "
            "in some years also gives them a hip bone-density scan. That's what makes it perfect for this "
            "question: I have the doctor-visit type information and the true bone-scan answer for the same "
            "person. I combined five survey cycles from 2005 to March 2020 — 56,769 people in total."
        ),
        explain=[
            "Cycles used: 2005–06 (D), 2007–08 (E), 2009–10 (F), 2013–14 (H), 2017–March 2020 (P_). 2011–12 had no femur DXA; 2015–16 and 2021–23 were not included.",
            "2017–18 is deliberately NOT loaded separately: CDC folded those people into the 2017–2020 'P_' files under new IDs (COVID stopped fieldwork in March 2020). Loading both counted women twice — see the data-integrity slide.",
            "Modules used: demographics (DEMO), body measures (BMX), DXA femur (DXXFEM), reproductive health (RHQ), osteoporosis questionnaire (OSQ), medical conditions (MCQ), diabetes (DIQ), smoking (SMQ), alcohol (ALQ), depression (DPQ), sleep (SLQ), diet (DR1/DR2TOT), supplements (DSQTOT), vitamin D blood test (VID), physical activity (PAQ).",
            "NHANES is public-domain, de-identified data, so no human-subjects consent was needed for analysis (check your fair's SRC rules and mention any form you filed).",
        ],
        questions=[
            ("Is NHANES representative of the U.S.?",
             "It is designed to be, using survey weights. I did not apply the weights, so my results describe this sample, not the whole U.S. population — that's listed as a limitation."),
            ("Why not use hospital records?",
             "As a student I don't have access to patient records, and NHANES gives a measured DXA on everyone in the sample, not just people a doctor chose to scan — which avoids selection bias."),
        ],
    ),
    dict(
        title="From raw NHANES files to one analysis table",
        time="1:00",
        purpose="Show you built the dataset yourself, carefully, from raw government files. Judges love seeing real data wrangling.",
        on_slide="Five steps: download 14 survey files × 5 cycles (70 CSVs) → keep 77 named columns → decode answer codes → join by person ID (SEQN) and stack cycles (56,769 rows) → derive the 15 predictors and the T-score behind an allow-list. Table mapping each NHANES file and code to the question it records and the predictor it becomes; the DXA scan columns become the answer key only.",
        script=(
            "NHANES doesn't come as one neat spreadsheet. Each survey cycle is split into separate files — "
            "demographics, body measurements, the bone scan, the osteoporosis questionnaire and so on — and "
            "every question has a code name. I downloaded fourteen files for each of the five cycles, seventy "
            "files in all, and kept only the 77 columns I needed, listed by name in my code. Then I decoded "
            "the answers: in these files 1 means yes and 2 means no, and codes like 7 or 9 mean refused or "
            "don't know, so those became blanks. I linked the files using each person's ID number and "
            "stacked the five cycles into one table of 56,769 people. Finally I built my predictors. For "
            "example, years since menopause is her age minus the age at her last period; prior fracture is "
            "yes if she ever broke her hip, spine or wrist. The bone-scan columns became the T-score — the "
            "answer key — and an allow-list makes sure no scan value can ever sneak in as an input."
        ),
        read=[
            "Top row, left to right: the five processing steps. Point at each as you name it.",
            "Table: read one row across, e.g. 'RHQ060 is the age at her last period; I turned it into years since menopause by subtracting it from her age.'",
            "The pink last row is the bone scan: it is the answer key and is never given to the models.",
        ],
        explain=[
            "The 14 modules per cycle: DEMO (demographics), BMX (body measures), DXXFEM (hip DXA), DR1TOT (diet recall), VID (vitamin D blood test), PAQ (physical activity), DPQ (depression), SMQ (smoking), ALQ (alcohol), DIQ (diabetes), MCQ (medical conditions), OSQ (osteoporosis questionnaire), RHQ (reproductive health), SLQ (sleep). Some are used only for the add-on tests.",
            "File names: 2005–2014 cycles use a letter suffix (DEMO_D, DEMO_E, DEMO_F, DEMO_H); 2017–March 2020 uses a 'P_' prefix (P_DEMO). The code builds each file name exactly — never a wildcard — so it can't pick up the wrong file.",
            "Two file formats: the 2005–2014 files were exported with text labels ('Yes', 'Female'), the 2017–2020 files with number codes (1, 2). One shared decoder handles both. Before this was fixed, the depression score was 80% missing because the arithmetic only worked on one format.",
            "Missing-value codes are set per question, not one global list: 7/9, 77/99, 777/999 or 7777/9999 depending on the question. A global list would wrongly delete a real 9 hours of sleep or 99 minutes of sitting.",
            "Plausibility windows: e.g. age at last period must be 20–70, drinks per day 1–30, sleep 2–14 hours. Values outside become blank.",
            "A data quirk: the 2017–2020 files store some zeros as a tiny 'denormal' number (5.4 × 10⁻⁷⁹), which is neither 0 nor blank and would break sums; the code snaps these to exactly 0.",
            "Joining: within a cycle, every file is left-joined to the demographics file on SEQN (the respondent ID), so everyone in DEMO stays even if they skipped a module. Cycles are then stacked: 56,769 rows.",
            "Derived predictors: years since menopause = age − RHQ060; prior fracture = any of OSQ010A/B/C (hip/spine/wrist); parental hip fracture = mother (OSQ170) or father (OSQ200); PHQ-9 = sum of DPQ010–090 when at least 5 of 9 were answered; sleep = SLD012 (2017+, half hours) else SLD010H; alcohol = none / < 3 / 3+ drinks per day from ALQ101/ALQ111 (drank in past year) and ALQ130 (drinks per day); diabetes = DIQ010 'yes' (borderline counted as no; recoding it changed AUC by 0.001).",
            "T-score from DXXNKBMD (femoral neck) and DXXOFBMD (total hip), using the lower of the two. These columns are on a deny-list; the 15 inputs are an allow-list. If a scan column ever appeared in the inputs, the program stops.",
            "Hard checks (asserts) on the cohort counts mean a change in the raw files would stop the program instead of silently changing results.",
        ],
        questions=[
            ("How long did the data cleaning take?",
             "[Your honest answer.] Most of the project time went into cleaning and checking the data, not the models — that's normal in data science."),
            ("How do you know the decoding is right?",
             "I checked counts against the CDC codebooks for each variable, and the code has assertions on the final cohort sizes. The duplicate-record problem was found exactly this way — by checking whether the numbers made sense."),
            ("Why not use the CDC's ready-made combined dataset?",
             "There isn't one for these variables across all five cycles; each cycle's files have to be linked by ID. Doing it myself also let me control every coding decision."),
        ],
    ),
    dict(
        title="Who was studied: 2,820 women of all races",
        time="0:45",
        purpose="Walk through the cohort funnel so the judge knows exactly who the result applies to.",
        on_slide="Funnel: 56,769 → female 28,644 → aged 50–65 4,317 → hip DXA 3,318 → postmenopausal 2,820. Excluded at the last step: 357 still having periods, 141 status unknown. By group: NH White 1,111, NH Black 660, Mexican American 441, Other Hispanic 315, Other / multiracial 293.",
        script=(
            "From those 56,769 people, I kept women aged 50 to 65 who had a hip scan — 3,318 of them, from "
            "every racial and ethnic group in the survey. Then I kept only women who were postmenopausal — "
            "no menstrual period in the past 12 months. I removed 357 who were still having periods and 141 "
            "whose status was unknown. My final group was 2,820 women: about 1,100 White, 660 Black, 440 "
            "Mexican American, 315 other Hispanic, and nearly 300 of other or multiple races."
        ),
        explain=[
            "Why all races: a screening tool has to work for every patient in the clinic. The project started with non-Hispanic White women only (1,111) to keep the T-score reference consistent; it was widened to all races in December 2026. The White-only results are kept as a comparison.",
            "T-score reference: ISCD recommends one reference — young White women from NHANES III — for women of every race in the U.S., so the same formula applies to everyone.",
            "Why 50–65: this is exactly the screening-gap group. Over 65 everyone should be scanned anyway.",
            "Why postmenopausal only (specialist ruling): still-cycling women are younger (median age 52) with much denser bone (mean T −0.29 vs −0.96); keeping them would make the task artificially easy and flatter the model.",
            "The 141 'unknown' are NOT premenopausal — status simply couldn't be determined. Never describe them as premenopausal.",
            "The code has hard checks (asserts) on 3,318 and 2,820 (and on 357 and 141), so if the data ever changed the program would stop rather than silently give different numbers.",
            "'Other / multiracial' is the NHANES category that includes Asian women in these files; it is too mixed to interpret on its own.",
        ],
        questions=[
            ("Why did you originally study only White women?",
             "The T-score reference comes from young White women, and I wanted a clean first comparison. But clinical guidance uses that same reference for every race, and a tool has to work for everyone — so I widened it. The White-only results (0.747 / 0.786) were very similar."),
            ("Why did so many people drop out at each step?",
             "Most of the drop is by design — men and other ages. The step that loses people unintentionally is the scan: 4,317 women were eligible but 3,318 had a usable hip DXA result."),
        ],
    ),
    dict(
        title="What the models predict: the T-score from the hip scan",
        time="1:00",
        purpose="Explain the outcome (the 'answer key') and the two cut-points.",
        on_slide="T-score formula; lower of femoral neck and total hip; two outcomes: T ≤ −1.0 (osteopenia or worse, 1,453 women, 52%) and T ≤ −2.5 (osteoporosis, 156 women, 5.5%); bar of 1,367 normal / 1,297 low bone mass / 156 osteoporosis.",
        script=(
            "The answer key for every woman comes from her actual hip scan. The scan measures bone mineral "
            "density, and I converted it to a T-score: how many standard deviations her bone density is "
            "below a healthy young adult. I used the lower of two hip sites, which is the standard medical "
            "rule. Then I made two yes-or-no targets. The main one is a T-score of minus 1 or lower — "
            "osteopenia or worse — which is the early-detection target; 1,453 women, about half, had it. The "
            "second is minus 2.5 or lower — osteoporosis — which is where treatment usually starts. 156 "
            "women, about 5 and a half percent, had that. Importantly, the models never see the scan. It is "
            "only used to grade their answers."
        ),
        explain=[
            "Formula: T = (patient BMD − young-adult mean) / young-adult SD.",
            "Reference values (NHANES III young non-Hispanic White women, Looker 1998; ISCD-recommended for all races in the U.S.): femoral neck mean 0.858 g/cm², SD 0.120; total hip mean 0.942, SD 0.122.",
            "Worked example: femoral-neck BMD 0.700 → (0.700 − 0.858) / 0.120 = −1.32 → osteopenia.",
            "Lowest-of-two rule = WHO/ISCD convention for diagnosis.",
            "Data leakage safeguard: every DXA-derived column is on a 'deny list' and the feature set is an 'allow list' of 15 named variables. If a scan variable ever slipped in, the code stops.",
            "Rates differ a lot by group: osteopenia or worse 31% in Black women, 51–58% in Hispanic and White women, 70% in Other / multiracial. That matters for the per-group slide.",
        ],
        questions=[
            ("Why use a young-adult reference instead of women your age?",
             "That's the clinical definition. A Z-score compares to same-age peers; the T-score compares to peak bone mass, which is what WHO uses to define osteoporosis in postmenopausal women."),
            ("Shouldn't each race have its own reference?",
             "That's been debated. Current ISCD guidance for the U.S. is to use the White female reference for all women, so diagnoses mean the same thing for everyone. I followed that."),
            ("Why not the spine?",
             "Lumbar-spine DXA wasn't available in all the cycles I used. Hip sites are the most consistent across cycles and are the sites used in fracture-risk tools."),
        ],
    ),
    dict(
        title="Fifteen predictors a doctor can collect at a visit",
        time="0:45",
        purpose="Show inputs are cheap and realistic: no imaging, no blood test.",
        on_slide="Seven domains — demographic, body size, reproductive, medical history, family history, lifestyle, mood & sleep — 15 variables, 16 model columns. Chosen with an osteoporosis specialist before modelling. Race is not one of them.",
        script=(
            "The models could only use things a primary-care doctor can get by asking or measuring at a "
            "visit — no scans, no blood tests. I worked with an osteoporosis specialist to choose fifteen "
            "predictors in seven groups: age and income; weight and BMI; years since menopause and whether "
            "she ever used estrogen; diabetes, prior fractures and steroid use; family history; smoking and "
            "alcohol; and depression score and sleep. The list was fixed before I trained any model, so I "
            "couldn't cherry-pick variables after seeing results."
        ),
        explain=[
            "Alcohol is three categories (none / < 3 / ≥ 3 drinks per day) per the specialist, which is why 15 variables become 16 columns.",
            "Race/ethnicity is deliberately NOT in the headline model. A version with race added is reported separately (per-group slide).",
            "Missing data: covered on the next slide (median fill learned inside each training fold; highest missingness alcohol 14.6%, income 10.0%).",
            "Each NHANES variable has its own missing-value codes (e.g., 99 means 'refused' for one question but is a real value for minutes of sitting), so missing codes were handled variable by variable.",
            "Extra variables tested separately as pre-specified 'arms': vitamin D (diet and blood), rheumatoid arthritis, depression cutoff, physical activity, sleep bands.",
        ],
        questions=[
            ("Why include income?",
             "Income-to-poverty ratio is a proxy for nutrition, healthcare access and lifestyle. In the White-only cohort it was an independent predictor; in the all-races cohort it was not (OR 1.00) once other factors were accounted for."),
            ("Why not include vitamin D or exercise in the main model?",
             "Physical activity was missing for an entire survey cycle (2005–06 used a different questionnaire), and vitamin D blood tests aren't routine. So I tested them as separate add-on analyses on the women who had them. Activity gave a tiny detectable gain; vitamin D didn't help."),
        ],
    ),
    dict(
        title="Handling missing answers without losing women",
        time="1:00",
        purpose="Show missing data was handled deliberately and fairly, and that it didn't create the result.",
        on_slide="Bar chart of % missing per predictor (alcohol 14.6%, income 10.0%, parent hip fracture 5.6%, family history 4.9%, years since menopause 2.3%, everything else under 1%). Four steps: recode first; real zeros are not missing (925 non-drinkers set to 0); median fill learned from training women only inside each fold; keep everyone (women with gaps had more osteoporosis, 8.0% vs 4.4%; dropping them loses 45% of osteoporosis cases). Check: complete-case AUC 0.750 vs 0.756 with filling. Physical activity never filled in.",
        script=(
            "Real survey data has gaps. Overall only 3.4 percent of answers were missing, but they weren't "
            "spread evenly: alcohol was missing for about 15 percent of women and income for 10 percent; "
            "almost everything else was under 6 percent. I handled this in four steps. First, I recoded "
            "'refused' and 'don't know' to blank, question by question. Second, I separated real zeros from "
            "true gaps: 925 women who don't drink left 'drinks per day' blank, but their real answer is "
            "zero, so I set it to zero instead of guessing. Third, the remaining gaps were filled with the "
            "median, and that median was learned only from the training women inside each round of "
            "cross-validation, so the test women never influenced it. Fourth, I kept everyone. Women with a "
            "missing answer actually had more osteoporosis — 8 percent versus 4 — so dropping them would "
            "have thrown away 45 percent of my osteoporosis cases and biased the sample. As a check, a model "
            "using only the 1,937 women with no gaps scored 0.750, close to 0.756 with filling — so the "
            "filling didn't create my result."
        ),
        read=[
            "Chart: one bar per predictor, longest at the top. Coral bars are the two over 10% (alcohol, income).",
            "Right side: four numbered steps in the order the code does them.",
            "Navy box: the check that proves imputation didn't drive the result.",
        ],
        explain=[
            "Missing by predictor (2,820 women): alcohol 14.6%, income-to-poverty ratio 10.0%, parental hip fracture 5.6%, family history 4.9%, years since menopause 2.3%, estrogen 0.7%, steroids 0.6%, sleep 0.5%, BMI / weight / PHQ-9 0.2%, prior fracture / diabetes 0.1%, age / smoking 0%.",
            "1,937 of 2,820 women (68.7%) have every predictor; 883 (31.3%) are missing at least one. 3.41% of all values are missing.",
            "Why median, not mean: income and drinks per day are skewed; the median isn't pulled by a few extreme values. Yes/no variables filled with the median become the most common answer.",
            "Why inside each fold: if the median were computed on all 2,820 women first, the test women would leak a little information into training. The scikit-learn pipeline (impute → scale → model) refits the median on each training fold only.",
            "Structural zero: the alcohol 'drinks per day' question is blank for women who said they did not drink in the past year. Leaving it blank would have filled them with the median (about 2 drinks a day), inventing drinking in non-drinkers.",
            "Who is missing: alcohol missingness was highest in the 2017–2020 cycle (23% vs 9–12% in earlier cycles); income was missing for about 18–21% of Hispanic and Black women vs about 5% of White women. Dropping incomplete records would therefore have skewed the race mix too.",
            "Women with any missing predictor: osteopenia or worse 55.4% vs 49.8%; osteoporosis 8.0% vs 4.4%. Complete-case analysis would keep only 85 of 156 osteoporosis cases.",
            "Complete-case check (exploratory, logistic regression, 5-fold CV): osteopenia+ 0.750 (1,937 women, 964 cases) vs 0.756 imputed; OST 0.752 vs 0.751. Osteoporosis 0.788 (85 cases) vs 0.807. The model–OST comparison for osteopenia+ looks the same either way.",
            "Physical activity is missing for everyone in 2005–06 (different questionnaire), so filling it in would be inventing a whole cycle's data. It is tested only as a pre-specified add-on on the 2,459 women who have it.",
            "More advanced option (future work): multiple imputation, which fills each gap several times to reflect uncertainty. With only 3.4% missing and the complete-case check agreeing, it is unlikely to change the conclusion.",
        ],
        questions=[
            ("Doesn't filling with the median make the data less accurate?",
             "A little, for the women with gaps, but it's far better than throwing them out — they had more osteoporosis, so dropping them would bias the results. And the complete-case check gave nearly the same answer."),
            ("Why not use a fancier method like multiple imputation?",
             "With 3.4% of values missing and the complete-case check agreeing, it's unlikely to matter, and median imputation is simple and leak-proof inside cross-validation. Multiple imputation is on my future-work list."),
            ("Is the data 'missing at random'?",
             "Not completely — women with gaps had more low bone density, and income was missed more often in some groups. That's exactly why I kept them rather than dropping them."),
        ],
    ),
    dict(
        title="Eight models compared on the same women",
        time="1:00",
        purpose="Explain the models in plain English and the comparators.",
        on_slide="Pipeline: fill missing → standardise → model. Five classifiers (logistic regression, elastic net, random forest, LightGBM, XGBoost) and three T-score regressors (ridge, random-forest, LightGBM). Benchmarks: OST and weight alone.",
        script=(
            "I compared eight machine-learning models. Five are classifiers: they directly predict yes or no "
            "for low bone density. These range from logistic regression — basically a weighted sum of risk "
            "factors turned into a probability — to random forests, which average 500 decision trees, and "
            "boosted trees like XGBoost, which build small trees that each fix the previous ones' mistakes. "
            "The other three are regressors: instead of yes or no, they predict the T-score number itself, "
            "and I rank women by how low it is. Every model runs inside the same pipeline — fill in missing "
            "values, put variables on the same scale, then fit — and all of that is learned only from "
            "training data. And every model is compared against two simple benchmarks: OST, and weight "
            "alone."
        ),
        explain=[
            "Logistic regression: log-odds = b0 + b1·x1 + … ; probability = 1 / (1 + e^−log-odds). L2 penalty shrinks coefficients to avoid overfitting.",
            "Elastic net: mixes L1 (can shrink some coefficients to exactly zero = variable selection) and L2 penalties (l1_ratio 0.5).",
            "Random forest: 500 trees, each grown on a bootstrap resample with random subsets of variables at each split; prediction = average vote. Results changed about 0.01 across leaf sizes 1–50.",
            "LightGBM / XGBoost: gradient boosting — 150 shallow trees (depth 2) added one at a time, each fitting the errors of the ensemble so far; heavily regularised (reg_lambda 50) because a few thousand women is still small for boosting.",
            "Regressors (ridge, RF, LightGBM on T-score): keep more information than a yes/no label — a woman at T = −2.4 and one at +0.5 are both 'no' for osteoporosis but very different. One regressor serves both cut-offs.",
            "Class imbalance (only 5.5% have osteoporosis) handled with 'balanced' class weights so the rare class counts more during training.",
            "Imputation and scaling inside the pipeline prevents 'data leakage' — the test women never influence how missing values are filled.",
        ],
        questions=[
            ("Why so many models?",
             "Different algorithms capture different patterns — linear effects versus interactions. Testing several tells me whether complex patterns exist. They didn't: simple logistic regression was as good as the boosted trees."),
            ("Isn't trying eight models and picking the best a form of cheating?",
             "It would be if I reported the best one's score directly. That's why I used nested cross-validation (next slide), which builds the model-picking step into the test."),
            ("What is a regressor vs classifier?",
             "A classifier outputs a probability of a yes/no outcome; a regressor outputs a number — here the predicted T-score."),
        ],
    ),
    dict(
        title="Testing it honestly: four layers of validation",
        time="1:15",
        purpose="This is your methods-rigor slide. Judges at state level look for it.",
        on_slide="Four layers: 5-fold cross-validation; nested CV (model chosen inside the training data only); paired bootstrap 95% CI vs OST; temporal validation (train 2005–2014, test 2017–2020). Metric: AUC.",
        script=(
            "Testing honestly was the most important part. First, cross-validation: I split the women into "
            "five groups, train on four, test on the fifth, and rotate, so every woman is tested by a model "
            "that never saw her. Second, nested cross-validation: because I tried eight models, I put the "
            "choice of the best model inside the training data too, so the final score isn't inflated by "
            "picking a winner after seeing the test results. Third, to compare against OST I used a "
            "bootstrap — resampling the women a thousand times — to get a 95 percent confidence interval on "
            "the difference. And fourth, I trained on the older survey years and tested once on the newest "
            "years, to see whether the model holds up over time. The score I use is AUC: the chance that the "
            "model ranks a randomly chosen woman with low bone density above a randomly chosen woman "
            "without it. 0.5 is a coin flip, 1.0 is perfect."
        ),
        explain=[
            "AUC = area under the ROC curve. ROC plots sensitivity vs (1 − specificity) at every threshold. Rough guide: 0.7–0.8 acceptable, 0.8–0.9 excellent.",
            "Stratified 5-fold: each fold keeps the same proportion of cases (52% / 5.5%). Random seed 42, so the run reproduces exactly.",
            "Nested CV: 5 outer folds × 3 inner folds. In each outer training set, all 8 models compete in an inner 3-fold CV; the winner is retrained on the full outer training set and scored on the untouched outer test fold. Osteopenia+ winners: elastic net (2 folds), ridge→T (2), LightGBM→T (1). Osteoporosis: ridge→T (4), LightGBM→T (1).",
            "Because a classifier's probability and a regressor's predicted T-score are on different scales, scores are converted to ranks within each fold before being pooled. (Skipping that step in an earlier exploratory script wrongly made the model look worse than OST — a bug I found and fixed.)",
            "Optimism = leaderboard best − nested: 0.000 (osteopenia+). For osteoporosis the nested score (0.822) is higher than the classifier leaderboard (0.809) because the T-score regressors, which won every fold, aren't on that leaderboard.",
            "Paired stratified bootstrap: resample cases and non-cases separately 1,000 times (keeps prevalence fixed); compute AUC(model) − AUC(OST) on the same resampled women each time; the 2.5th and 97.5th percentiles are the 95% CI. If the CI includes 0 → 'not separable'.",
            "Temporal validation: 1,948 women (2005–2014) for training, 872 women (2017–2020) for testing, used only once.",
            "Sample size check (Riley 2020): need ≈ 10 events per predictor. Osteopenia+: smaller class 1,367 / 16 → 85 EPP (ample). Osteoporosis: 156 / 16 = 9.75 EPP → just under the guideline.",
        ],
        questions=[
            ("Why not just split 80/20 once?",
             "A single split is noisy — the result depends on which women land in the test set. Cross-validation uses every woman as a test case once."),
            ("What does 'not separable' mean exactly?",
             "The 95% confidence interval for the difference between my model and OST includes zero, so I can't rule out that they're equally good."),
            ("What's the p-value?",
             "One-sided bootstrap p vs OST was 0.044 for osteopenia+ and under 0.001 for osteoporosis. For osteopenia+ the p is just under 0.05 but the 95% interval still touches zero, so I call it not separable — the interval is the more conservative test."),
        ],
    ),
    dict(
        title="A data-integrity check that changed my answer",
        time="1:15",
        purpose="Your strongest 'scientist' moment. Show you caught your own error.",
        on_slide="In the original White-only cohort: before the fix AUC 0.836, beat OST by +0.089. After removing 176 women counted twice: 0.763 (+0.010, not separable). Chart of the four decomposition stages. A permanent fingerprint check now stops the program if any duplicate appears; the all-races cohort passes it.",
        script=(
            "Here's the most important thing I learned. An early version of my model scored an AUC of about "
            "0.83 and clearly beat OST. That seemed great — too great. When I investigated, I found that "
            "the CDC had re-released the 2017–2018 survey inside the 2017–2020 files with new ID numbers. I "
            "had loaded both, so 176 women were in my data twice under different IDs. During "
            "cross-validation, one copy could land in training and the other in testing — so the model was "
            "partly being tested on women it had already memorised. I matched records by a physical "
            "fingerprint — both bone densities, weight, height and age — removed the duplicates, and the "
            "AUC dropped by 0.07, to about the same as OST. I withdrew my earlier result and built a check "
            "into the program so this can never happen silently again. When I expanded to all races, the "
            "same check found zero duplicates."
        ),
        explain=[
            "Decomposition (original White-only cohort; 15-variable panel and model set held fixed): A. 6 cycles, all DXA (duplicates in) n 1,484, AUC 0.836, OST 0.747, Δ +0.089 [+0.070, +0.107]; B. 6 cycles, postmenopausal n 1,272, 0.831, Δ +0.098; C. 5 cycles (duplicates removed), all DXA n 1,308, 0.763, Δ +0.010 [−0.005, +0.024]; D. 5 cycles, postmenopausal n 1,111, 0.755, Δ +0.016 [−0.001, +0.030].",
            "Duplicate fix alone (A→C) cost 0.073; the menopause restriction alone (A→B) cost only 0.005. So the drop was from the leak, not from narrowing the cohort.",
            "Why IDs didn't catch it: 2017–18 SEQNs (93,703–102,956) and 2017–2020 SEQNs (109,263–124,822) never overlap, so a standard duplicate-ID check sees nothing.",
            "Why it inflates AUC: cross-validation splits rows, not people. A twin record in the training fold lets a flexible model (especially random forest) 'recognise' the test woman.",
            "The fingerprint check uses femoral-neck BMD, total-hip BMD, weight, height and age; the code asserts zero matches. All-races cohort: 3,306 of 3,318 records have a complete fingerprint, 0 matches.",
            "A second, smaller lesson: an exploratory all-races script pooled scores from different model types without ranking them first, which made the model look worse than OST (0.712). The main pipeline ranks within folds; fixing the script gave 0.757.",
            "Earlier figures of AUC 0.810 / 0.806 / 0.833 are withdrawn — never quote them.",
        ],
        questions=[
            ("How did you know something was wrong?",
             "The jump over OST was much bigger than published studies with similar inputs, and the random forest was the big winner — a sign it was memorising. That made me audit the data rather than celebrate."),
            ("Could there be other duplicates you missed?",
             "The fingerprint check runs on every record with complete measurements and finds zero matches. Two identical BMDs, weight, height and age by chance is essentially impossible."),
            ("Why does this matter beyond your project?",
             "Duplicate or overlapping records are a known cause of inflated results in medical ML. Some published NHANES models pool overlapping releases; this is a concrete example of why audits matter."),
        ],
    ),
    dict(
        title="Results: how accurate were the models?",
        time="1:00",
        purpose="Give the headline numbers clearly.",
        on_slide="Nested-CV AUC 0.757 (osteopenia or worse) and 0.822 (osteoporosis); OST 0.751 and 0.800 on the same women. Bar chart of all eight models for osteopenia (0.742–0.758). Logistic regression as good as complex models.",
        script=(
            "Here are the results. Using honest nested cross-validation, the model scored an AUC of 0.757 "
            "for osteopenia or worse, and 0.822 for osteoporosis. Both are in the acceptable-to-good range "
            "and match published studies that used similar information. The chart shows all eight models "
            "for osteopenia: they're all between about 0.74 and 0.76. Simple logistic regression did as well "
            "as the fancy boosted trees. And OST — that two-number formula — scored 0.751 and 0.800 on the "
            "exact same women."
        ),
        read=[
            "Left cards: the two headline numbers. Big number = model's nested-CV AUC; small grey line = OST on exactly the same women.",
            'Right chart: one bar per model for osteopenia or worse, plus OST in grey at the top. Teal = the logistic-regression family.',
            "The chart's axis starts at 0.70, not 0, so the bars exaggerate differences: every model is within 0.02 of the others.",
            'Say what AUC means once more: 0.757 means that if you pick one woman with low bone density and one without, the model ranks the right one higher about 76% of the time.',
        ],
        explain=[
            'Why nested-CV rather than the best bar: picking the top bar after seeing results is optimistic. Nested CV makes the model choice inside each training fold, so 0.757 / 0.822 already pays for the choice. For osteopenia+ the optimism turned out to be 0.000.',
            'What AUC 0.757 means in plain words: the probability that a randomly chosen woman with osteopenia or worse gets a higher score than a randomly chosen woman without it.',
            "Osteopenia+ 5-fold CV, same folds for all eight (variable-ablation baseline): ridge→T 0.758, logistic 0.756, elastic net 0.756, LightGBM→T 0.756, LightGBM 0.754, XGBoost 0.751, RF→T 0.748, random forest 0.742 (OOB 0.741). Classifier leaderboard file: logistic 0.757.",
            "Osteoporosis classifier leaderboard: logistic 0.809, elastic net 0.809, random forest 0.794, LightGBM 0.792, XGBoost 0.789. The nested estimate (0.822) chose the ridge T-score regressor in 4 of 5 folds.",
            "At a 0.5 cut-off, logistic regression: sensitivity 71% / specificity 65% (osteopenia+); 73% / 73% (osteoporosis).",
            "Random forest's training AUC is 1.000 by design (it memorises training rows); its out-of-bag AUC is the honest in-sample number. Don't rank models by train/test gap.",
            "White-only comparison (original cohort, 1,111 women): 0.747 / 0.786 vs OST 0.739 / 0.780. Within the all-races model, White women score 0.750 vs OST 0.739.",
            "Comparable literature: Wu 2023 (NHANES postmenopausal) 0.752–0.764; Shim 2020 (Korea) 0.65–0.74; Huang 2026 meta-analysis pooled ≈ 0.77, ML 0.74 vs regression 0.75.",
            "Why osteoporosis scores higher than osteopenia: it's a more extreme group (much lighter, older) so it's easier to tell apart — but it rests on 156 cases, so it's less precise.",
        ],
        questions=[
            ("Why didn't the complex models win?",
             "With mostly linear relationships (lighter = lower bone density), there are no complex interactions for trees to find. This matches a 71-study review (Christodoulou 2019) that found no average benefit of ML over logistic regression for clinical prediction."),
            ("Is 0.76 good?",
             "It's acceptable discrimination and in line with comparable studies. It's better than the 0.63–0.66 reported for standard tools in the WHI study of women 50–64, though that was a different population and outcome definition."),
        ],
    ),
    dict(
        title="The model beats OST for osteoporosis",
        time="1:00",
        purpose="Lead with the win for osteoporosis, then state the osteopenia result plainly.",
        on_slide="Dot-and-interval chart: gain over OST +0.007 [−0.001, +0.014] (osteopenia+) and +0.021 [+0.008, +0.035] (osteoporosis); over weight alone +0.011 [+0.002, +0.020] and +0.031 [+0.015, +0.049]. Verdict: beats OST for osteoporosis; comparable to OST for osteopenia or worse; beats weight alone for both.",
        script=(
            "Did the fifteen-variable model beat OST? Each dot is how much better the model was, and the "
            "line is the 95 percent confidence interval. Teal means the interval clears zero. For "
            "osteoporosis — the level where treatment starts — the model beat OST by 0.021, and that gain is "
            "statistically real. It also beat body weight alone for both targets. For osteopenia or worse, "
            "the model was comparable to OST: ahead by 0.007, but the interval touches zero. So my "
            "hypothesis was supported for osteoporosis. The size of the gain is in the range published "
            "studies report, and unlike most of them I tested it formally."
        ),
        read=[
            'Each row compares the model with one comparator. The dot = model AUC minus comparator AUC; the line = 95% confidence interval from 1,000 bootstrap resamples.',
            'Dashed vertical line = zero = no gain. If the whole line is to the right of zero (teal dot), the gain is statistically real.',
            'Row 3 (osteoporosis vs OST): dot at +0.021, whole line right of zero → beats OST.',
            'Row 1 (osteopenia+ vs OST): dot at +0.007 but the line just touches zero (red dot) → comparable, not separable.',
            'Rows 2 and 4: the model beats weight alone for both targets, so the other predictors do add something beyond weight.',
        ],
        explain=[
            'How the bootstrap works here: draw 2,820 women with replacement (keeping cases and non-cases in proportion), compute both AUCs on the same resample, store the difference; repeat 1,000 times. The middle 95% of differences is the interval.',
            'In concrete terms, +0.021 AUC means that for about 2 more of every 100 case/non-case pairs, the model ranks the woman with osteoporosis higher than OST does.',
            "Osteopenia+: model 0.757 vs OST 0.751, Δ +0.007 [−0.001, +0.014], p = 0.044 → not separable (CI-based verdict); vs weight alone 0.746, Δ +0.011 [+0.002, +0.020] → beats.",
            "Osteoporosis: model 0.822 vs OST 0.800, Δ +0.021 [+0.008, +0.035], p < 0.001 → beats; vs weight alone 0.791, Δ +0.031 [+0.015, +0.049] → beats.",
            "Why osteoporosis now shows a gain when the White-only study didn't: twice as many cases (156 vs 76), so the study can now detect a difference of this size. The White-only estimate (+0.007) had an interval wide enough to include +0.02.",
            "'Not separable' ≠ 'equivalent'. Proving equivalence needs a pre-agreed margin (future work).",
            "Context: published studies with plausible OST performance report gains of about +0.02 to +0.05, mostly without formal tests. This result sits at the low end, with a formal test.",
            "What the model offers that OST doesn't: a calibrated individual probability, explicit referral thresholds, and a framework that can add new validated predictors.",
        ],
        questions=[
            ("Is a 0.02 improvement worth a 15-question model?",
             "Honestly, maybe not on its own. It's statistically real but clinically small. The case for the model is the calibrated probability and referral rule it provides; the case for OST is that it needs only two numbers. I'd want a specialist's view on whether 0.02 changes practice."),
            ("Why do you call osteopenia 'not separable' if p is 0.044?",
             "Because my pre-set rule uses the 95% confidence interval, and it runs from −0.001 to +0.014 — it includes zero. That's the more conservative test, and I set it before seeing the results."),
        ],
    ),
    dict(
        title="Does it work for every group?",
        time="1:00",
        purpose="Show fairness across race/ethnicity and address the race-as-input question before a judge raises it.",
        on_slide="Bar chart, osteopenia or worse: model (no race) vs OST within each group — NH White 0.75 vs 0.74, NH Black 0.76 vs 0.77, Mexican American 0.70 vs 0.69, Other Hispanic 0.75 vs 0.74, Other / multiracial 0.72 vs 0.74. Callouts: bone density differs by group; adding race as an input gives 0.768 vs 0.751.",
        script=(
            "Because the cohort now includes all races, I checked how one model does within each group. For "
            "osteopenia or worse, it's within about 0.03 of OST in every group — slightly ahead in White and "
            "Hispanic women, slightly behind in Black women and in the 'other or multiracial' group. Bone "
            "density really does differ by group: only 31 percent of Black women had osteopenia or worse, "
            "compared with 70 percent in the other or multiracial group. When I added race as an input, the "
            "model pulled a bit further ahead of OST for osteopenia, to 0.768. But race is a social "
            "category, and race-adjusted formulas are being withdrawn elsewhere in medicine, so my headline "
            "model leaves race out."
        ),
        read=[
            'Chart: for each group, teal bar = the model without race, grey bar = OST, on the same women. Group size is under each label.',
            'Compare bars within a group, not across groups: groups differ in size and in how common low bone density is.',
            'The axis starts at 0.60, so small gaps look bigger than they are; every pair is within about 0.03.',
            'Top box: why groups differ. Bottom box: what happens if race is added as an input.',
        ],
        explain=[
            'Why AUC can differ between groups even with one model: AUC within a group depends on how spread out weight and age are in that group and how common the outcome is, not just on the model.',
            "Per-group AUCs (osteopenia+, headline model without race; pooled out-of-fold scores): NH White 0.750 vs OST 0.739 (n 1,111); NH Black 0.764 vs 0.768 (660); Mexican American 0.702 vs 0.692 (441); Other Hispanic 0.754 vs 0.744 (315); Other / multiracial 0.715 vs 0.738 (293).",
            "Osteoporosis per group (no race): White 0.797 vs 0.780; Black 0.936 vs 0.924; Mexican American 0.825 vs 0.797; Other Hispanic 0.785 vs 0.746; Other / multiracial 0.729 vs 0.705 — but only 16–76 cases per group, so these are unreliable (the Black-women figure rests on 18 cases).",
            "With race indicators added (sensitivity analysis, outputs/all_races): osteopenia+ 0.768 vs OST 0.751, Δ +0.017 [+0.007, +0.026]; osteoporosis 0.820 vs 0.800, Δ +0.020 [+0.001, +0.038] — no better than without race.",
            "Why race helps osteopenia+: at the same weight and age, average bone density differs by group (Black women are heavier and have much higher BMD, mean T −0.44; 'Other / multiracial', which includes Asian women, are lighter with lower BMD, mean T −1.42). OST ignores this.",
            "Why the headline leaves race out: (1) race is a social category, not biology; (2) race-based adjustments in kidney (eGFR) and lung-function equations have been withdrawn; (3) the model without race is already close to OST in every group.",
            "Group AUCs are not formally compared (no CIs per group); treat them as a check, not a finding.",
        ],
        questions=[
            ("Is it OK to use race in a medical model?",
             "It's debated. Race is a social category, and using it can embed inequities — but ignoring real differences in average bone density can also miscalibrate risk. I report both versions and chose the race-free one as my headline. I'd want to test alternatives, like better body-composition measures, before using race."),
            ("Why is the model weaker in the 'other or multiracial' group?",
             "That group mixes Asian and multiracial women, who are on average much lighter with lower bone density. One pooled model fits them least well. NHANES has a separate Asian category in newer files, which I could use in future."),
        ],
    ),
    dict(
        title="What drives risk: body weight dominates",
        time="1:15",
        purpose="Interpret the model like a clinician — which factors matter and how much.",
        on_slide="Forest plot of adjusted odds ratios. Significant: weight 0.47 per 10 kg (protective); prior fracture 2.09, family history 1.37, age 1.22 per 5 y, depression score 1.10 per 5 points, years since menopause 1.07 per 5 y (risk); BMI 1.22 (a leftover of weight). Callouts: remove weight + BMI → AUC 0.758 → 0.590; age + weight alone = 0.750.",
        script=(
            "Which risk factors matter? This is a forest plot of odds ratios from logistic regression. Left "
            "of the line means protective, right means higher risk, and colored means statistically "
            "significant. Body weight stands out: every extra 10 kilograms cut the odds of low bone density "
            "roughly in half. A prior fracture doubled the odds, and family history, older age, more years "
            "since menopause and a higher depression score all raised them. When I removed weight and BMI "
            "from the model, accuracy fell from 0.758 to 0.590 — close to a coin flip. And a model with only "
            "age and weight scored 0.750 — essentially OST's score."
        ),
        read=[
            'Forest plot: each row is one predictor. The dot is the odds ratio; the line is its 95% confidence interval.',
            "The vertical line at 1 means 'no effect'. Left of 1 = protective (lower odds); right of 1 = higher risk.",
            "Colored = the interval doesn't cross 1 (statistically significant); grey = can't tell from no effect.",
            'Odds ratios are per unit shown in the label (per 10 kg, per 5 years, yes vs no), so compare them with that in mind.',
            "Right cards: weight's effect in words, what happens when weight is removed, and how close age + weight alone gets to OST.",
        ],
        explain=[
            "Two different questions on one slide: odds ratios say how strongly each factor is linked to low bone density holding the others fixed; ablation (removing a block and re-testing AUC) says how much the model's accuracy depends on it.",
            "Odds ratio (OR): how the odds of the outcome multiply per unit of the predictor, holding the others constant. OR 0.47 per 10 kg → each 10 kg cuts odds by 53%. OR 2.09 for prior fracture → about double the odds.",
            "7 of 16 columns have a 95% CI excluding 1: weight 0.47 (0.42–0.54); prior fracture 2.09 (1.60–2.76); family history 1.37 (1.07–1.74); age 1.22 (1.10–1.35) per 5 y; years since menopause 1.07 (1.02–1.13) per 5 y; PHQ-9 1.10 (1.00–1.20) per 5 points; BMI 1.22 (1.02–1.44) per 5 kg/m².",
            "BMI above 1 is NOT a clinical finding: weight and BMI are 93% correlated, weight absorbs the adiposity effect, and BMI becomes a leftover that mostly encodes height. Dropping both together is the honest test (block ablation, Δ 0.166 [0.145, 0.188]).",
            "CIs come from 500 stratified bootstrap refits of the logistic regression.",
            "Why weight protects bone (clinical view): mechanical loading (Wolff's law); fat tissue makes estrogen after menopause (aromatase); more muscle pulling on bone. In Table 1, women with osteoporosis averaged 24 kg lighter than those with normal BMD (60.0 vs 83.8 kg).",
            "Prior fracture: a fracture from minor trauma is itself a sign of fragile bone — one of the strongest clinical risk factors in FRAX.",
            "Changes from the White-only cohort: estrogen use (0.59 → 0.88) and income (0.90 → 1.00) are no longer significant; family history, years since menopause and depression score now are. Hormone-therapy use and income differ a lot between groups, which can shift these estimates.",
            "Permutation importance agrees: shuffling weight costs 0.28 AUC (logistic) / 0.17 (forest), more than ten times any other variable (next: prior fracture 0.010).",
            "Block ablation: history/family block 0.008 [0.002, 0.013]; menopause/hormone and lifestyle blocks ≈ 0.",
            "Diabetes OR 0.77 (ns) is the expected direction: the 'diabetic bone paradox' — type 2 diabetes is associated with higher BMD but higher fracture risk.",
        ],
        questions=[
            ("Does this mean being heavier is healthy?",
             "No. Higher weight is linked with denser bone, but obesity raises many other risks, including some fractures. The finding means low body weight is a red flag for bone density, not that people should gain weight."),
            ("Why isn't smoking significant? It's a known risk factor.",
             "Smoking was more common in the osteoporosis group (54% vs 40%), but once weight, age and the others are accounted for, the extra effect wasn't detectable (OR 1.15, CI 0.95–1.39). Smoking may also partly act through lower body weight."),
            ("Why does depression score show up?",
             "Depression and some antidepressants are linked to bone loss in other studies, so it's plausible — but the effect is small (OR 1.10 per 5 points, lower CI right at 1.00) and dropping it doesn't change AUC."),
        ],
    ),
    dict(
        title="Can a clinic trust the predicted risk?",
        time="1:15",
        purpose="Explain calibration in plain language and prove the probabilities mean what they say.",
        on_slide="Calibration curve (predicted vs observed, by tenths of women). What 'calibrated' means. Table by risk band: under 30% → 23% predicted / 21% observed (489 women); 30–50% → 40% / 40% (835); 50–70% → 60% / 58% (829); 70%+ → 79% / 81% (667). Brier 0.205 vs 0.250; average predicted 51.9% vs 51.5% observed; calibration slope 1.01 on newer years.",
        script=(
            "A clinic doesn't just need the model to put women in the right order — it needs the risk "
            "number itself to be true. That's called calibration. If the model tells 100 women they each "
            "have a 40 percent risk, about 40 of them should really have low bone density. To check, I "
            "sorted the women by predicted risk into ten equal groups and compared the average prediction "
            "with what the scans actually showed. On the chart, each dot is one group, and the dashed line "
            "is perfect agreement. The dots stay close to the line from about 20 percent all the way to 85 "
            "percent. The table shows the same thing in four bands: when the model said about 40 percent, "
            "exactly 40 percent had it; when it said 79 percent, 81 percent had it. Overall it predicted "
            "51.9 percent and 51.5 percent really had it. And when I trained on the old survey years and "
            "tested on the newest, the calibration slope was 1.01 — almost perfect. So a doctor can read "
            "the number literally."
        ),
        read=[
            "Chart axes: across = what the model predicted for a group; up = the fraction of that group whose scan really showed osteopenia or worse.",
            "Dashed diagonal = perfect calibration. Teal line = the calibrated model used in the table; orange = before calibration (both close).",
            "Table: read across a row — 'the 835 women told 30 to 50 percent averaged 40 percent predicted, and 40 percent really had it.'",
            "Navy boxes: Brier score (lower is better; 0.250 is what you'd get by telling everyone 51.5%), overall average, and the slope on newer years.",
        ],
        explain=[
            "Calibration vs discrimination: AUC (discrimination) asks whether higher-risk women get higher scores. Calibration asks whether the numbers are right. A model can rank perfectly yet say 90% when the truth is 50% — that model would mislead a patient.",
            "How the curve is made: out-of-fold predictions (each woman scored by a model that never saw her), sorted and split into 10 equal groups of about 282 women; each dot = (mean predicted, fraction observed).",
            "Deciles, predicted → observed: 0.19 → 0.17, 0.28 → 0.25, 0.35 → 0.39, 0.42 → 0.39, 0.49 → 0.50, 0.55 → 0.54, 0.62 → 0.56, 0.69 → 0.69, 0.77 → 0.82, 0.84 → 0.84. Largest gap about 6 points; no systematic over- or under-prediction.",
            "Risk bands: < 30%: 489 women, 23% predicted / 21% observed; 30–50%: 835, 40% / 40%; 50–70%: 829, 60% / 58%; ≥ 70%: 667, 79% / 81%.",
            "Predictions range from 13% to 89%: the model never claims certainty, which is honest given AUC 0.745.",
            "Brier score = average of (predicted probability − actual 0 or 1)². Lower is better. Telling everyone the average (51.5%) gives 0.515 × 0.485 ≈ 0.250. Calibrated model: 0.205; uncalibrated: 0.206.",
            "Why a calibrated random forest: random forests tend to squeeze probabilities toward the middle; sigmoid (Platt) calibration fits a small logistic curve on top to correct this. Its AUC is 0.745 (very close to the nested 0.757).",
            "Why the logistic models in the main analysis aren't used here: they use 'balanced' class weights, which deliberately shift probabilities to help with the rare class, so their raw probabilities aren't calibrated.",
            "Newer years (temporal validation, unweighted logistic regression): slope 1.01 (1.00 = perfect), mean predicted 50.3% vs observed 53.1%, Brier 0.198. For osteoporosis the slope was 0.90 (slightly too spread out).",
            "Caveat: prevalence rose over time, so a clinic with a different case mix should update the baseline (re-calibrate) before using fixed thresholds.",
        ],
        questions=[
            ("What's the difference between calibration and AUC?",
             "AUC measures ranking — whether higher-risk women get higher scores. Calibration measures whether the probabilities are numerically correct. A model can rank perfectly but say 90% when the truth is 50%."),
            ("Why does calibration matter to a patient?",
             "Because the doctor will say the number out loud: 'you have about a 60 percent chance of low bone density.' If that number is wrong, the patient and doctor make decisions on bad information."),
            ("Does OST give a probability?",
             "No. OST gives a score — like 1.0 or −2.3 — with fixed cut-offs. My model gives a probability that I've shown matches reality, which is easier to explain and to set a referral rule on."),
            ("Why do some dots fall off the line?",
             "Each dot is about 280 women, so random variation of a few percentage points is expected. The biggest gap is about 6 points, and the dots fall on both sides of the line rather than all above or below."),
        ],
    ),
    dict(
        title="Turning risk into a scan-referral rule",
        time="1:00",
        purpose="Translate the model into a decision a clinic could actually make, with the trade-offs visible.",
        on_slide="Referral table at thresholds 50 / 40 / 35 / 30% and scan-everyone: scans ordered, osteopenia+ found, osteoporosis found, scans that find a case (PPV), scans avoided. Highlighted 35%: 2,137 scans, 1,294 of 1,453 osteopenia+ (89%), 151 of 156 osteoporosis, 683 scans avoided (24%). Cards: 35% rule; top half finds 991 vs about 727 at random (+36%); the clinic chooses the trade-off.",
        script=(
            "Because the risk numbers are trustworthy, a clinic can turn them into a rule: scan every woman "
            "whose risk is above some threshold. This table shows what happens at different thresholds. At "
            "35 percent, the clinic would order 2,137 scans instead of 2,820. That still finds 89 percent of "
            "the women with osteopenia or worse — and 151 of the 156 women with osteoporosis, missing only "
            "five — while skipping about one scan in four. A lower threshold misses fewer women but saves "
            "fewer scans; a higher one saves more scans but misses more. If a clinic can only afford to scan "
            "half its patients, using the model to pick which half finds 991 cases, compared with about 727 "
            "by picking at random — 36 percent more. The point is that the clinic can choose the trade-off "
            "it wants, with the numbers in front of it."
        ),
        read=[
            "Each row is one possible rule: 'scan every woman whose predicted risk is at least this much.'",
            "Read the highlighted 35% row across: scans ordered → osteopenia+ found → osteoporosis found → how often a scan finds a case → scans saved.",
            "Bottom row is today's alternative, scanning everyone: finds all cases but needs every scan, and only 52% of scans find a case.",
            "Moving up the table (higher threshold) saves more scans but misses more women.",
        ],
        explain=[
            "Full table (calibrated RF, out-of-fold, 2,820 women): ≥ 50% → 1,496 scans, 1,019 osteopenia+ found (70.1%), 136 of 156 osteoporosis, PPV 68.1%, NPV 67.2%, 1,324 avoided (47%). ≥ 40% → 1,906, 1,196 (82.3%), 146, PPV 62.7%, NPV 71.9%, 914 avoided (32%). ≥ 35% → 2,137, 1,294 (89.1%), 151, PPV 60.6%, NPV 76.7%, 683 avoided (24%). ≥ 30% → 2,331, 1,350 (92.9%), 154, PPV 57.9%, NPV 78.9%, 489 avoided (17%). ≥ 25% → 2,493, 1,393 (95.9%), 60 osteopenia+ missed.",
            "Definitions: sensitivity = cases found ÷ all cases. PPV ('scans that find a case') = cases found ÷ scans ordered. NPV = women not referred who really are fine ÷ all not referred. Scans per case found = 1/PPV: 1.65 at 35% vs 1.94 if you scan everyone.",
            "Why osteoporosis is caught so well even though the rule is built for osteopenia+: women with osteoporosis are at the extreme (lightest, oldest), so they almost always have high predicted risk. At 35%, only 5 of 156 fall below the line.",
            "Top-half rule (ranked by the nested-CV score): 1,410 scans find 991 cases (PPV 70.3%) vs 51.5% × 1,410 ≈ 727 for a random half — 264 more cases, +36%.",
            "Thresholds were not tuned to look good; they are round numbers shown side by side. A clinic would pick one based on its scanner capacity and how much it fears missing a case.",
            "Caveat from temporal validation: fixed thresholds depend on local prevalence, so a clinic should re-check them on its own patients. 'Scan the top X%' rules don't have this problem.",
            "These are the same women the model was evaluated on (out-of-fold), not a new clinic; real-world numbers would likely be a little worse.",
        ],
        questions=[
            ("Is missing 159 women acceptable?",
             "It depends on the clinic's goal. At 30% it misses 103; at 25% only 60, but it saves just 12% of scans. Only 5 of the 156 osteoporosis cases are missed at 35%. The point is that the table makes the trade-off explicit."),
            ("Could OST do the same thing?",
             "OST has fixed cut-offs (for example, below 2 = refer). You could build a similar table for OST, and it would look similar for osteopenia — they have nearly the same AUC. The model's advantage is a probability you can explain to a patient, and a slightly better ranking for osteoporosis."),
            ("Who decides the threshold?",
             "Ideally the clinic and its specialists, based on how many scans they can do and how costly a missed case is. My job is to show them the consequences of each choice."),
        ],
    ),
    dict(
        title="Does it hold up over time?",
        time="1:00",
        purpose="Temporal validation: the closest thing to a new-data test. Report the mixed result honestly.",
        on_slide="Trained on 2005–2014 (1,948 women), tested once on 2017–2020 (872 women): AUC 0.733 osteopenia+ (OST 0.753) and 0.805 osteoporosis (OST 0.782). Calibration slope 1.01; predicted 50% vs observed 53%. Prevalence by cycle 48 → 54%.",
        script=(
            "Cross-validation mixes women from all years. A tougher test is time: I trained only on the "
            "2005 to 2014 surveys and tested once on the 2017 to 2020 survey, which the model had never seen. "
            "The good news: the probabilities held up — the calibration slope was 1.01, almost perfect, and "
            "the model predicted 50 percent risk where 53 percent was observed. For osteoporosis the model "
            "was ahead of OST, 0.805 versus 0.782, though not by a statistically clear margin. But for "
            "osteopenia, the model that won on the older years — a random-forest regressor — actually did "
            "worse than OST on the new years, 0.733 versus 0.753. Plain logistic regression tied OST at "
            "0.762. So over time, the model's edge over OST did not hold."
        ),
        read=[
            'Top left: the design — train on the older four cycles, test once on the newest.',
            'Two numbers: model test AUC for each target, with OST on the same 872 women in brackets.',
            "Grey box: probabilities stayed accurate (slope 1.01), but the edge over OST for osteopenia didn't carry over.",
            'Right chart: percentage of women with osteopenia or worse in each cycle; the newest (coral) is higher than the oldest.',
        ],
        explain=[
            "Why this matters: cross-validation mixes years, so it can't detect drift. A model that only works on the years it was trained on would fail in a clinic next year.",
            "Test cycle: 872 women, 463 osteopenia+ (53.1%), 53 osteoporosis (6.1%). Train: 1,948 women, 990 / 103.",
            "Algorithm chosen on training cycles only: RF→T (osteopenia+) and ridge→T (osteoporosis). Range of all 8 algorithms on the test cycle: 0.733–0.762 and 0.779–0.806.",
            "Vs OST on the test cycle: osteopenia+ −0.020 [−0.035, −0.004] → OST better; osteoporosis +0.024 [−0.006, +0.051] → not separable. Unweighted logistic regression: +0.010 [−0.003, +0.023] and +0.020 [−0.012, +0.051], both not separable.",
            "Why the train-selected model lost: in training CV the eight models were within 0.011 of each other, so 'the winner' was close to a coin toss; the random-forest regressor won by a hair on old data and transferred worst. Lesson: when models tie, prefer the simplest.",
            "Calibration (unweighted logistic regression): mean predicted 50.3% vs observed 53.1%; slope 1.01 (osteopenia+), 0.90 (osteoporosis); Brier 0.198 vs 0.250 constant.",
            "Prevalence by cycle: 48.1%, 49.0%, 50.7%, 54.5%, 53.1%. The rise is smaller than in the White-only cohort (53 → 64%). Cause not established — real change or DXA scanner/software change.",
            "Unweighted LR was used for calibration because balanced class weights deliberately shift probabilities.",
        ],
        questions=[
            ("Doesn't losing to OST on new data undermine your model?",
             "It shows the edge is fragile, which is why I call the gain small. The specific model that won on old data transferred worst; simple logistic regression tied OST. That's consistent with my main message: for osteopenia, the extra variables don't add a reliable advantage over weight and age."),
            ("Is temporal validation the same as external validation?",
             "No. Same survey design, same scanning protocol, just later years. It tests stability over time, not transfer to a real clinic. External validation is the next step."),
        ],
    ),
    dict(
        title="Adding more information barely helped",
        time="0:45",
        purpose="Show the pre-specified tests, which make the conclusions more convincing.",
        on_slide="Seven pre-specified add-ons, each compared to a base model on the same women: vitamin D + calcium intake, blood vitamin D, rheumatoid arthritis, depression ≥ 10, physical activity (two versions), sleep bands. Only physical activity gave a just-detectable gain (+0.004); the rest ≈ 0.",
        script=(
            "Before running them, I wrote down seven extra tests: would adding vitamin D and calcium intake, "
            "a vitamin D blood test, rheumatoid arthritis, depression, physical activity, or sleep "
            "categories improve the model? Each was compared to the base model on exactly the same women. "
            "Only physical activity made a detectable difference, and it was tiny — four thousandths of AUC. "
            "Everything else changed nothing. Because I committed to these tests in advance, these answers "
            "are real findings, not things I went looking for after the fact."
        ),
        read=[
            'Each row = one extra variable added to the 15-predictor model. Dot = change in AUC; line = 95% interval.',
            'Dashed line at zero = no change. Note the axis runs only from −0.010 to +0.015, so these are tiny effects.',
            'Teal dots (the two physical-activity versions) are the only ones whose interval clears zero: +0.004.',
            'Grey dots sit on zero: vitamin D, rheumatoid arthritis, depression cutoff and sleep bands added nothing.',
        ],
        explain=[
            "C vitamin D + calcium intake: n 2,412, Δ −0.001 [−0.003, +0.002]. D serum 25(OH)D: n 2,387, −0.000 [−0.003, +0.001]. E rheumatoid arthritis: n 2,446, −0.001. F PHQ-9 ≥ 10: n 2,815, −0.001. I MET-min/week + sitting: n 2,459, +0.004 [+0.000, +0.008]. I2 moderate + vigorous min + sitting: +0.004 [+0.001, +0.009]. J sleep in 5 bands: n 2,807, +0.001.",
            "Physical activity's +0.004 is statistically detectable but clinically negligible; it was not detectable in the smaller White-only cohort (+0.004 [−0.002, +0.009]).",
            "Each arm uses only the women who have that measurement, and compares to a base model refitted on those same women — apples to apples.",
            "Sensitivity analyses: diabetes recoded (borderline = diabetic, or dropped) → AUC 0.758 / 0.757; femoral-neck-only outcome 0.753; total-hip-only 0.769.",
            "MET-minutes: vigorous activity 8 METs, moderate/walking/biking 4 METs × days × minutes, from the WHO GPAQ approach. Activity data absent for 2005–06 (older questionnaire), so arms I/I2 use 2,459 women from 2007 on.",
            "Why vitamin D intake might not help: people with low intake are often told to take supplements (reverse causation), and a single diet recall is noisy.",
        ],
        questions=[
            ("Exercise is known to protect bone — why such a small effect?",
             "Self-reported activity is noisy, and its effect may be partly captured by weight already. Also, lifetime exercise (especially in youth when peak bone mass is built) matters more than current minutes per week, which is what NHANES asks."),
            ("Why is 'pre-specified' important?",
             "If you test many things after seeing results, some will look significant by chance. Writing the tests down first means the answer is genuine."),
        ],
    ),
    dict(
        title="Conclusions",
        time="1:00",
        purpose="Answer the question; give the clinical take-home.",
        on_slide="Four conclusions: works across all races (0.757 / 0.822), calibrated; beats OST for osteoporosis (+0.021), comparable for osteopenia+; weight and age carry the signal; data-integrity audit changed the answer by 0.07.",
        script=(
            "To conclude. Using only information from a regular doctor's visit, my model identified "
            "postmenopausal women aged 50 to 65 of all races with low bone density, with acceptable accuracy "
            "and trustworthy probabilities. It beat the guideline OST formula for osteoporosis, and was "
            "comparable to it for osteopenia or worse. The reason the margin is modest is that body weight "
            "and age carry almost all of the signal. "
            "For a doctor, that's a practical message: a scale and a birthdate already get you most of the "
            "way, and a calibrated model can turn that into a clear rule for who to send for a scan. And for "
            "anyone doing machine learning on medical data: audit your data. One hidden duplication problem "
            "inflated my accuracy by 0.07 and would have led me to the wrong conclusion."
        ),
        explain=[
            "Frame it correctly: 'the model beats OST for osteoporosis and is comparable for osteopenia or worse'. Always name the target: never 'beats OST' on its own, and never 'the model doesn't work'.",
            "Clinical bottom line: low body weight, older age within 50–65, prior fracture, and family history of osteoporosis should prompt a DXA referral discussion.",
        ],
        questions=[
            ("What would you tell a doctor to do differently tomorrow?",
             "Use weight and age — OST or this model — for every postmenopausal woman under 65, and treat a prior fracture as a strong reason to scan. Don't expect extra lifestyle questions to sharpen the referral decision much."),
        ],
    ),
    dict(
        title="Limitations",
        time="0:45",
        purpose="Show you know the boundaries of your result before a judge points them out.",
        on_slide="No external validation; few osteoporosis cases (156; 16–76 per race group); broad race groups ('Other / multiracial' mixes Asian and multiracial women), ages 50–65 only; no survey weights; cross-sectional; hip only; self-reported inputs; survey ≠ clinic.",
        script=(
            "My study has limitations. It hasn't been tested on an outside clinical population yet. The "
            "osteoporosis target has 156 cases — just under the recommended number for a model this size, and "
            "only 16 to 76 in each race group. The race categories are broad: 'other or multiracial' lumps "
            "together very different women. I didn't use NHANES survey weights, so the results describe this "
            "sample, not the whole country. It predicts current bone density, not future fractures. And some "
            "inputs, like past fractures and steroid use, are self-reported."
        ),
        explain=[
            "Each limitation has a matching future-work item — say so if asked.",
            "Survey weights: needed for national prevalence estimates; for prediction accuracy within the sample they matter less, but the limitation is real.",
            "Falls history — a strong fracture predictor — was not available in NHANES.",
        ],
        questions=[
            ("Which limitation worries you most?",
             "External validation. Studies that tested NHANES models on other populations saw AUC drop by about 0.03–0.06. I'd expect something similar in a real clinic — and my own time-based test already showed the edge over OST is fragile."),
        ],
    ),
    dict(
        title="Next steps",
        time="0:45",
        purpose="Show where the project goes next, including the race-as-input question.",
        on_slide="Validate externally; explain the prevalence drift; equivalence test vs OST. Broaden: calibrate and check each race group, ages 50–79, new predictors. Build: point score, web calculator, clinic pilot. Open question: should race be an input? (with race: 0.768 vs OST 0.751).",
        script=(
            "Next, I'd like to test the model on an outside clinical population, and check and calibrate it "
            "separately for each race group. An open question is whether race should be an input at all: "
            "with race added, the model edges further ahead of OST for osteopenia, but race-adjusted "
            "formulas are being withdrawn elsewhere in medicine, so I'd test alternatives first. I also want "
            "to find out why bone-density prevalence rose over time, add predictors like height loss and "
            "falls, and turn the logistic model into a simple score or web calculator a clinic could pilot."
        ),
        explain=[
            "With race indicators (outputs/all_races): osteopenia+ 0.768 vs OST 0.751, Δ +0.017 [+0.007, +0.026]; osteoporosis 0.820 vs 0.800, Δ +0.020 [+0.001, +0.038].",
            "Alternatives to race worth testing: body composition (waist, arm circumference), measured height loss, newer NHANES race categories that separate Asian women, group-specific recalibration of one race-free model.",
            "Other planned work: decision curve analysis (net benefit), formal equivalence testing vs OST/ORAI/OSIRIS/FRAX with a pre-agreed margin, SHAP explanations, rule-out analysis (NPV), medication classes (PPIs, aromatase inhibitors, thyroid hormone, anticonvulsants), age range 50–79.",
        ],
        questions=[
            ("Where would you get external data?",
             "Options include a health-system primary-care population with DXA, the Women's Health Initiative, or Korea's KNHANES, which has a similar design."),
        ],
    ),
    dict(
        title="Thank you (acknowledgements and references)",
        time="0:20",
        purpose="Credit help and show the work is grounded in literature.",
        on_slide="Thanks to the osteoporosis specialist and mentors; data from CDC NHANES; key references.",
        script=(
            "I'd like to thank [specialist name] for guiding the choice of variables and clinical decisions, "
            "[mentor names] for their support, and the CDC for making NHANES public. Thank you — I'm happy "
            "to take questions."
        ),
        explain=[
            "Be clear about what you did yourself vs what mentors advised (fairs ask this). Typical split: you wrote and ran the analysis code, made design decisions with guidance, interpreted results; the specialist set the clinical variable list and menopause definition.",
            "Tools: Python 3.12, pandas, NumPy, scikit-learn, LightGBM, XGBoost, matplotlib.",
        ],
        questions=[
            ("What part did you do yourself?",
             "Answer truthfully and specifically. Be ready to describe a piece of code you wrote and a decision you made, e.g., the duplicate fingerprint audit."),
        ],
    ),
]
