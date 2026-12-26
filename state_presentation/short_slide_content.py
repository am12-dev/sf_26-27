"""Content for the short (under 7 minutes) deck and its bullet-point talk guide.

Each slide: title, time (m:ss), and 3-5 talking points as (point, short description).
build_short_deck.py puts the points in the speaker notes; build_short_talk_guide.py
turns them into the Word guide. Numbers come from outputs/*.csv of the all-races run.
"""

SHORT_SLIDES = [
    {'title': 'Title', 'time': '0:15', 'points': [
        ('Introduce yourself', 'Name, school and category, in one breath.'),
        ('The question in one line', 'Can information from an ordinary doctor\u2019s visit flag low bone density without a scan?'),
        ('What they will see', '2,820 women, machine learning against the guideline formula, and a tool patients can try.'),
    ]},
    {'title': 'A silent disease and a screening gap', 'time': '0:35', 'points': [
        ('Silent until it breaks', 'Osteoporosis has no symptoms; the first sign is often a broken hip, wrist or spine.'),
        ('Screening starts at 65', 'Routine DXA scans begin at 65. Under 65, the doctor has to decide who needs one.'),
        ('Today\u2019s tools are weak', 'Risk tools score about 0.63\u20130.66 AUC in women 50\u201364, where 0.5 is a coin flip.'),
        ('The need', 'A better way to pick who gets a scan, using information the clinic already has.'),
    ]},
    {'title': 'Question and hypothesis', 'time': '0:30', 'points': [
        ('Question', 'Can machine learning, using only visit information, find postmenopausal women aged 50\u201365 with low bone density?'),
        ('Hypothesis', 'A model with 15 risk factors will do better than the OST formula.'),
        ('The bar to clear', 'OST = 0.2 \u00d7 (weight in kg \u2212 age). It is cited by the USPSTF and needs only a scale and a birthdate.'),
        ('Two targets', 'Osteopenia or worse (T-score \u2264 \u22121.0) and osteoporosis (T-score \u2264 \u22122.5).'),
    ]},
    {'title': 'Data: 2,820 women with real hip scans', 'time': '0:40', 'points': [
        ('NHANES', 'A CDC national health survey: five cycles from 2005 to 2020, 56,769 people.'),
        ('The answer key', 'Each woman had a hip DXA scan. Its T-score grades the models and is never an input.'),
        ('Who was studied', '2,820 postmenopausal women of all races aged 50\u201365: 1,453 with osteopenia or worse, 156 with osteoporosis.'),
        ('15 predictors', 'Chosen with an osteoporosis specialist: age, weight, BMI, fractures, family history, menopause, medicines, lifestyle, mood, sleep.'),
        ('Cleaning', 'Decoded 70 raw files, set missing-value codes per question, and filled gaps inside each training fold.'),
    ]},
    {'title': 'Testing it honestly', 'time': '0:45', 'points': [
        ('Eight models', 'Logistic regression, elastic net, random forest, LightGBM, XGBoost and three T-score regressors.'),
        ('Nested cross-validation', 'The model is chosen inside the training data only, so the test women never help pick it.'),
        ('Same women, same yardstick', 'Every model is compared with OST on the same women, with bootstrap confidence intervals.'),
        ('Test over time', 'Train on 2005\u20132014, then test once on 2017\u20132020.'),
        ('I audited my own data', 'The CDC re-released 2017\u201318 under new IDs, so 176 women in my original cohort were counted twice. That inflated accuracy by 0.073. I removed them and added an automatic check.'),
    ]},
    {'title': 'Result: the model beats OST for osteoporosis', 'time': '0:45', 'points': [
        ('Osteoporosis', 'AUC 0.822 vs OST 0.800: a gain of +0.021, interval +0.008 to +0.035, entirely above zero.'),
        ('Osteopenia or worse', '0.757 vs 0.751: comparable to OST, because the interval crosses zero.'),
        ('Beats weight alone', 'For both targets, so the extra risk factors do add something.'),
        ('Hypothesis', 'Supported for osteoporosis. The gain is in the range published studies report (+0.02 to +0.05).'),
    ]},
    {'title': 'What drives risk: body weight', 'time': '0:30', 'points': [
        ('Weight dominates', 'Each extra 10 kg roughly halves the odds of low bone density (odds ratio 0.47).'),
        ('Remove body size', 'Without weight and BMI, accuracy falls from 0.758 to 0.590.'),
        ('Other risk raisers', 'A past fracture (2.09), family history (1.37), older age and more years since menopause.'),
        ('Why OST is hard to beat', 'A scale and a birthdate already carry most of the signal.'),
    ]},
    {'title': 'Does it work for everyone, and over time?', 'time': '0:35', 'points': [
        ('Every group', 'Within 0.03 of OST in all five racial groups, with no race input.'),
        ('Adding race', 'Raises osteopenia+ AUC to 0.768, but race in clinical tools is debated, so my main model leaves it out.'),
        ('Probabilities held up', 'On newer years: calibration slope 1.01, predicted 50% vs observed 53%.'),
        ('Honest caveat', 'On newer years, the model chosen on old data trailed OST for osteopenia+ (0.733 vs 0.753).'),
    ]},
    {'title': 'How a clinic could use it', 'time': '0:40', 'points': [
        ('Trustworthy percentages', 'When the model says 40%, about 40% of those women really have low bone density (Brier 0.205).'),
        ('Referral rule at 35%', 'Finds 89% of women with osteopenia or worse and 151 of 156 with osteoporosis.'),
        ('Fewer scans', 'Skips 683 of 2,820 scans, about 1 in 4.'),
        ('The clinic chooses', 'A lower cutoff misses fewer women but saves fewer scans; the table shows the trade-off.'),
    ]},
    {'title': 'From model to a tool patients can try', 'time': '0:30', 'points': [
        ('A one-page prototype', 'Women answer the same 15 questions in plain language; it works offline and saves nothing.'),
        ('Plain-language answer', '\u201cAbout 9 in 10 women with answers like yours\u2026\u201d, plus what raised or lowered it and a next step.'),
        ('Same science', 'Logistic regression on the same predictors: AUC 0.756, and its percentages match reality.'),
        ('Safeguards', 'Checks age and menopause, shows a crisis line, and says clearly it is not a diagnosis; clinician review comes before any public use.'),
    ]},
    {'title': 'Conclusions and next steps', 'time': '0:40', 'points': [
        ('Main finding', 'Visit information alone identified low bone density in women of all races (AUC 0.757 and 0.822).'),
        ('Versus the guideline tool', 'Beats OST for osteoporosis; comparable for osteopenia or worse.'),
        ('Lesson', 'Weight and age carry most of the signal, and auditing my data changed the answer.'),
        ('Limits', 'Not yet tested in a clinic, only 156 osteoporosis cases, hip scans only, survey answers not clinic records.'),
        ('Next', 'Validate in a clinic population, check each group separately, and have clinicians review the tool.'),
    ]},
    {'title': 'Thank you', 'time': '0:10', 'points': [
        ('Thank your helpers', 'The osteoporosis specialist, your mentors and the CDC for public NHANES data.'),
        ('Close with the headline', '\u201cA doctor\u2019s visit can flag osteoporosis risk a little better than today\u2019s formula.\u201d'),
        ('Invite questions', 'Smile, pause, and say \u201cI\u2019d be happy to take your questions.\u201d'),
    ]},
]


# Word-for-word script for each slide, about 150 words per minute so it fits the times above.
SHORT_SCRIPTS = [
    # 1. Title (0:15)
    "Hi, I\u2019m [name] from [school]. My project asks a simple question: can the information from an ordinary "
    "doctor\u2019s visit flag women with low bone density, without a scan? I tested this on 2,820 women from a national "
    "health survey.",
    # 2. Problem (0:35)
    "Osteoporosis is silent. There are no symptoms until a bone breaks, often the hip, wrist or spine, after a minor fall. "
    "In the U.S., routine bone density scans start at 65. Before that, the doctor has to decide who needs one, and the "
    "tools they have are weak: in women aged 50 to 64 they score about 0.63 to 0.66, where 0.5 is a coin flip. Doctors need "
    "a better way to pick out these women using information they already have.",
    # 3. Question (0:30)
    "So my question was: can machine learning, using only visit information, find postmenopausal women aged 50 to 65 with "
    "low bone density? My hypothesis was that a model with 15 risk factors would beat OST, a formula that uses just weight "
    "and age. OST is cited by the national screening guideline, so it is the bar to clear. I looked at two targets: "
    "osteopenia or worse, and osteoporosis.",
    # 4. Data (0:40)
    "My data came from NHANES, a CDC survey: five cycles from 2005 to 2020, 56,769 people. I narrowed that to 2,820 "
    "postmenopausal women of all races aged 50 to 65 who had a hip scan. The scan\u2019s T-score was the answer key: "
    "1,453 women had osteopenia or worse and 156 had osteoporosis. The models never saw the scan. They used 15 predictors "
    "chosen with an osteoporosis specialist, like weight, age, past fractures, family history and menopause. I decoded "
    "70 raw files to build this table.",
    # 5. Methods (0:45)
    "I trained eight models, from logistic regression to boosted trees. I used nested cross-validation, which means the "
    "model is chosen using training data only, so the women it is tested on never help pick it. Every model was compared "
    "with OST on the same women, with confidence intervals, and I also trained on older years and tested on the newest. "
    "Along the way I audited my own data. The CDC had re-released the 2017 to 2018 survey under new ID numbers, so 176 "
    "women in my original cohort were counted twice. That made my early accuracy look 0.073 too high. I removed them and "
    "added an automatic check.",
    # 6. Results (0:45)
    "Here is the main result. For osteoporosis, my model scored 0.822, compared with 0.800 for OST. That gain of 0.021 has "
    "a confidence interval entirely above zero, so the model beats OST for osteoporosis. For osteopenia or worse, it scored "
    "0.757 against 0.751: comparable to OST, because that interval crosses zero. The model also beat weight alone for both "
    "targets. So my hypothesis is supported for osteoporosis, and the size of the gain matches what published studies report.",
    # 7. Drivers (0:30)
    "What drives the risk? Body weight, by far. Every extra 10 kilograms roughly halves the odds of low bone density. If I "
    "remove weight and BMI, accuracy drops from 0.758 to 0.590. A past fracture and family history also raise risk. This "
    "explains why OST is so hard to beat: a scale and a birthdate already carry most of the signal.",
    # 8. Groups and time (0:35)
    "Does it work for everyone? Without using race as an input, the model stayed within 0.03 of OST in all five racial "
    "groups. Adding race raised accuracy a little, but race in clinical tools is debated, so I left it out. On newer years "
    "the predicted risks held up well: 50 percent predicted versus 53 percent observed. One honest caveat: on those newer "
    "years, the model chosen on old data trailed OST for osteopenia or worse.",
    # 9. Clinic use (0:40)
    "How could a clinic use this? First, the percentages can be trusted: when the model says 40 percent, about 40 percent "
    "of those women really have low bone density. Then a clinic can pick a cutoff. At 35 percent, the model would find 89 "
    "percent of women with osteopenia or worse and 151 of the 156 with osteoporosis, while skipping about 1 in 4 scans. "
    "The table shows the trade-off for other cutoffs, so a clinic can choose.",
    # 10. Web tool (0:30)
    "I also turned the model into a prototype web tool. A woman answers the same 15 questions in plain language, and she "
    "gets an answer like \u201cabout 9 in 10 women with answers like yours had low bone density\u201d, plus what raised "
    "her estimate and a next step. Nothing is saved, and it is clearly marked as not a diagnosis. It still needs clinician "
    "review before anyone uses it.",
    # 11. Conclusions (0:40)
    "To conclude: using only visit information, my model identified low bone density in women of all races. It beats OST "
    "for osteoporosis and is comparable for osteopenia or worse. Weight and age carry most of the signal, and auditing my "
    "own data changed my answer. It is not yet tested in a clinic and has only 156 osteoporosis cases, so my next steps are "
    "to validate it in a clinic population, check each group separately, and have clinicians review the tool.",
    # 12. Thanks (0:10)
    "Thank you to my specialist, my mentors and the CDC. I\u2019d be happy to take your questions.",
]
assert len(SHORT_SCRIPTS) == len(SHORT_SLIDES)
