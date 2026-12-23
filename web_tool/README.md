# Bone Density Check (patient web tool, demo)

`bone_density_check.html` is a single self-contained page. Double-click it to open it in any browser.
Everything runs in the browser: no answers are sent or stored. No internet connection is needed.

**Status: student research prototype.** It has not been validated in clinics. Check with your
mentor and the fair's Scientific Review Committee before sharing it publicly.

## What it does
- Asks the 15 predictors used in the study. Every question except age, height, weight and
  menopause status can be answered "Not sure". A "Not sure" answer gets the training median, which
  is the same imputation the model was validated with.
- The nine PHQ-9 mood questions are grouped in one grid and can be skipped. As in the study, a
  score is used only if at least 5 of the 9 are answered. Answering the self-harm item shows the
  988 crisis line.
- Income is asked as household size plus an income bracket. It is converted to the
  income-to-poverty ratio using the 2025 HHS poverty guidelines for the 48 contiguous states, and
  capped at 5 as NHANES does.
- Women outside the study population get a message instead of a number: under 50, over 65, still
  having periods, or already diagnosed or treated.
- The result is the chance of osteopenia or worse, shown as "about N in 10" with a figure graphic.
  It lists the answers that raised or lowered the estimate and gives plain-language next steps.
  "Talk to your doctor" starts at 35%.

## The model
Same 15 predictors (16 columns) and pipeline as the main analysis: median imputation, then
standard scaling, then L2 logistic regression. Unlike the main analysis it is fitted **without**
balanced class weights, so its output is a calibrated probability. It is fitted on all 2,820 women
and race is not an input.

Honest performance comes from 5-fold out-of-fold predictions. All numbers are in
`model_params.json`:

| | |
|---|---|
| AUC | 0.756 (OST 0.751) |
| Brier score | 0.200 (0.250 = guessing the average) |
| Calibration slope | 0.96 |
| Average predicted vs observed | 51.6% vs 51.5% |
| At the 35% line | flags 89% of osteopenia+ and 152 of 156 osteoporosis |

## Rebuilding
```
python web_tool/export_model.py
```
This refits the model, writes `model_params.json` and fills `template.html` into
`bone_density_check.html`. The script stops with an error if the page's formula does not
reproduce scikit-learn's probabilities for all 2,820 women.
